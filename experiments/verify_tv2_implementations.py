#!/usr/bin/env python3
"""
Independent re-implementation check for the TV2 metrics and meta-metrics.

Each registered metric / meta-metric is compared with a brute-force reference written from the
paper's (or the docstring's, for project-defined items) formula, on random inputs and on the
real subjects. Run from code/:

    python experiments/verify_tv2_implementations.py [--subjects tcas replace ...] [--trials 200]

Prints one line per check (max absolute difference) and exits non-zero if any check fails.
References:
  - MC: diff_cov() in https://github.com/nus-test/metamorphic_coverage (Code/mc/scripts/coverage_metamorphic.py),
    metric_method = 0: per element XOR of "count != 0" between the two arms, then gcovr -a sums the per-pair
    files, so an element is in MC(T) when any pair has it in its XOR.
  - Cao et al. QSIC 2013 distances: formulas as documented in mteval/metrics/distance/_distances.py (paper not accessible).
  - CV: Ba et al. Table 5 recomputed from Table 4 (see main()).
  - Somers' D: scipy.stats.somersd. AUC / A12: brute force over all (positive, negative) pairs.
"""
import argparse
import sys
import warnings
from itertools import product

import numpy as np
from scipy import stats

from mteval.core.subject import Subject
from mteval.meta_metrics import (a12_median_split, auc_roc, coefficient_of_variation, concordance_ratio,
                                 false_alarm_rate, false_security_rate, saturation_rate, selection_regret,
                                 top_k_precision)
from mteval.meta_metrics.decision.fault_revelation import revelation_lift
from mteval.metrics.base import get_metric

FAILS = []


def check(name, got, ref, tol=1e-9):
    got, ref = np.asarray(got, float), np.asarray(ref, float)
    both_nan = np.isnan(got) & np.isnan(ref)
    diff = np.where(both_nan, 0.0, np.abs(got - ref))
    d = float(np.nanmax(diff)) if diff.size else 0.0
    bad = (not np.all(np.isfinite(diff))) or d > tol
    if bad:
        FAILS.append(name)
    print(f"[{'FAIL' if bad else ' ok '}] {name:48s} max|diff| = {d:.2e}")


# ------------------------------------------------------------------ reference metric formulas
def ref_metrics(src, fol):
    """src, fol: (k, E) hit counts of one suite. Returns dict metric -> value (per the papers / docstrings)."""
    a, b = src > 0, fol > 0
    E = src.shape[1]
    # Ba et al. artifact diff_cov (metric_method = 0), then union over pairs (gcovr -a)
    per_pair = np.zeros_like(a, dtype=int)
    for i, j in product(range(a.shape[0]), range(E)):
        per_pair[i, j] = 0 if (a[i, j] and b[i, j]) or (not a[i, j] and not b[i, j]) else 1
    mc = float((per_pair.sum(axis=0) > 0).sum()) / E
    out = {"MC_line": mc, "C_diff": mc}
    out["C_pair"] = float(np.any(a & b, axis=0).mean())
    out["C_sub"] = 0.5 * (out["C_diff"] + out["C_pair"])
    counts = src.sum(axis=0).astype(float) + fol.sum(axis=0)
    p = counts[counts > 0] / counts.sum()
    h = float(-(p * np.log2(p)).sum() / np.log2(E)) if counts.sum() > 0 and E > 1 else 0.0
    out["C_diff_entropy"] = min(1.0, mc * (0.6 + 0.4 * h))
    out["MC_pairmean"] = float(np.mean([np.mean(a[i] != b[i]) for i in range(len(a))]))
    # Cao et al.: statement (lines) Manhattan / frequency Manhattan / frequency Hamming, mean over MGs
    out["SCMD"] = float(np.mean([np.sum(a[i] != b[i]) for i in range(len(a))]))
    out["SFMD"] = float(np.mean([np.sum(np.abs(src[i].astype(int) - fol[i])) for i in range(len(a))]))
    out["SFHD"] = float(np.mean([np.sum(src[i] != fol[i]) for i in range(len(a))]))
    # project ED_* (docstrings)
    jac, wj, cos = [], [], []
    for i in range(len(a)):
        u, n = np.sum(a[i] | b[i]), np.sum(a[i] & b[i])
        jac.append(1 - n / u if u else 0.0)
        x, y = np.log2(src[i] + 1.0), np.log2(fol[i] + 1.0)
        mx = np.maximum(x, y).sum()
        wj.append(1 - np.minimum(x, y).sum() / mx if mx else 0.0)
        nx, ny = np.linalg.norm(src[i]), np.linalg.norm(fol[i])
        cos.append(0.0 if nx == ny == 0 else (1.0 if nx == 0 or ny == 0 else 1 - float(src[i] @ fol[i]) / (nx * ny)))
    out["ED_jaccard"], out["ED_weighted"], out["ED_cosine"] = np.mean(jac), np.mean(wj), float(np.clip(np.mean(cos), 0, 1))
    return out


def ref_branch(src, fol):
    a, b = src > 0, fol > 0
    E = src.shape[1]
    return {"MC_branch": float(np.any(a ^ b, axis=0).sum()) / E,
            "BCMD": float(np.mean([np.sum(a[i] != b[i]) for i in range(len(a))])),
            "BFMD": float(np.mean([np.sum(np.abs(src[i].astype(int) - fol[i])) for i in range(len(a))])),
            "BFHD": float(np.mean([np.sum(src[i] != fol[i]) for i in range(len(a))]))}


def check_metrics_random(trials, rng):
    names = list(ref_metrics(np.ones((2, 3)), np.ones((2, 3))))
    got = {m: [] for m in names + ["MC_branch", "BCMD", "BFMD", "BFHD", "MC_perMR"]}
    ref = {m: [] for m in got}
    for _ in range(trials):
        n, k, E = 12, int(rng.integers(1, 8)), int(rng.integers(2, 15))
        lines = rng.integers(0, 4, size=(n, 2, E)) * (rng.random((n, 2, E)) < 0.5)
        br = rng.integers(0, 3, size=(n, 2, E + 1)) * (rng.random((n, 2, E + 1)) < 0.5)
        mr = rng.choice(["m1", "m2", "m3"], size=n)
        tel = {"lines": lines, "branches": br, "mr_ids": mr}
        suite = np.sort(rng.choice(n, size=k, replace=False))
        r = ref_metrics(lines[suite, 0], lines[suite, 1]) | ref_branch(br[suite, 0], br[suite, 1])
        lab = mr[suite]
        a, b = lines[suite, 0] > 0, lines[suite, 1] > 0
        r["MC_perMR"] = float(np.mean([np.any((a ^ b)[lab == m], axis=0).mean() for m in np.unique(lab)]))
        for m in got:
            got[m].append(get_metric(m).compute(suite, dict(tel)))
            ref[m].append(r[m])
    for m in got:
        check(f"metric {m} (random, {trials} suites)", got[m], ref[m], tol=1e-6)


def check_metrics_real(subjects, rng):
    for sid in subjects:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tel = Subject(sid).telemetry
        n = len(tel["mr_ids"])
        for _ in range(3):
            suite = np.sort(rng.choice(n, size=25, replace=False))
            L, Bm = np.asarray(tel["lines"][suite]), np.asarray(tel["branches"][suite])
            r = ref_metrics(L[:, 0], L[:, 1]) if L.shape[2] < 2000 else None
            if r is None:  # large subjects: vectorized reference for the union-based metrics only
                a, b = L[:, 0] > 0, L[:, 1] > 0
                r = {"MC_line": float(np.any(a != b, axis=0).mean()), "C_pair": float(np.any(a & b, axis=0).mean())}
            r |= {"MC_branch": float(np.any((Bm[:, 0] > 0) != (Bm[:, 1] > 0), axis=0).mean()),
                  "BCMD": float(np.mean(np.sum((Bm[:, 0] > 0) != (Bm[:, 1] > 0), axis=1)))}
            gotv = [get_metric(m).compute(suite, tel) for m in r]
            check(f"metric {sid}: {','.join(r)}", gotv, list(r.values()), tol=1e-6)


# ------------------------------------------------------------------ meta-metrics
def bf_auc(s, f):
    med = np.median(f)
    pos = f > med
    if pos.all() or not pos.any():
        pos = f >= med
    P, N = s[pos], s[~pos]
    if len(P) == 0 or len(N) == 0 or np.std(s) < 1e-9:
        return 0.5
    return np.mean([(p > q) + 0.5 * (p == q) for p in P for q in N])


def bf_a12(s, f):
    med = np.median(s)
    hi, lo = f[s >= med], f[s < med]
    if len(hi) == 0 or len(lo) == 0:
        return 0.5
    return np.mean([(x > y) + 0.5 * (x == y) for x in hi for y in lo])


def check_meta(trials, rng):
    got = {k: [] for k in ["concordance_ratio", "auc_roc", "a12_median_split", "cv_ddof1", "selection_regret", "top10_precision",
                           "false_security_rate", "saturation_rate", "false_alarm_rate"]}
    ref = {k: [] for k in got}
    for _ in range(trials):
        n = int(rng.integers(20, 80))
        f = np.round(rng.random(n), int(rng.integers(1, 3)))  # ties in faults, like MS_mt
        s = np.round(f * rng.uniform(0, 1) + rng.random(n), int(rng.integers(1, 3)))
        got["concordance_ratio"].append(concordance_ratio(s, f))
        ref["concordance_ratio"].append((1 + stats.somersd(s, f).statistic) / 2 if np.std(s) > 0 and np.std(f) > 0 else 0.5)
        got["auc_roc"].append(auc_roc(s, f))
        ref["auc_roc"].append(bf_auc(s, f))
        got["a12_median_split"].append(a12_median_split(s, f))
        ref["a12_median_split"].append(bf_a12(s, f))
        got["cv_ddof1"].append(coefficient_of_variation(s))
        ref["cv_ddof1"].append(np.std(s, ddof=1) / np.mean(s))
        got["selection_regret"].append(selection_regret(s, f))
        ref["selection_regret"].append(f.max() - f[s == s.max()].mean())
        got["false_security_rate"].append(false_security_rate(s, f))
        hi = s >= 0.8
        ref["false_security_rate"].append(np.mean(f[hi] <= 1e-9) if hi.any() else np.nan)
        got["saturation_rate"].append(saturation_rate(s, f))
        sat = s >= 0.99
        ref["saturation_rate"].append(np.mean(f[sat] < 0.99) if sat.any() else np.nan)
        got["false_alarm_rate"].append(false_alarm_rate(s, f))
        low = s < np.median(s)
        ref["false_alarm_rate"].append(np.mean(np.isclose(f[low], f.max(), atol=1e-5)) if low.any() and f.max() > 1e-9 else np.nan)
        # top-10% precision: expectation over random tie-breaking, estimated by brute force (exact when untied)
        k = max(1, int(n * 0.1))
        good = f >= np.sort(f)[::-1][k - 1] - 1e-9
        hits = []
        for _r in range(400):
            order = np.lexsort((rng.random(n), -s))
            hits.append(good[order[:k]].sum() / k)
        got["top10_precision"].append(top_k_precision(s, f, 0.10))
        ref["top10_precision"].append(np.mean(hits))
    for k in got:
        tol = 0.03 if k == "top10_precision" else 1e-9  # Monte-Carlo reference
        check(f"meta {k} ({trials} random inputs)", got[k], ref[k], tol=tol)
    # Chekam-style lift with a suite x fault matrix
    S, F = 60, 7
    s = rng.random(S)
    r = rng.random((S, F)) < 0.4
    top = s >= np.quantile(s, 0.9)
    keep = r.any(axis=0)
    check("meta fault_revelation (suite x fault matrix)", revelation_lift(s, r, 0.10),
          np.mean([r[top, j].mean() - r[:, j].mean() for j in range(F) if keep[j]]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subjects", nargs="*", default=["tcas", "replace", "totinfo", "sqlite", "duckdb"])
    ap.add_argument("--trials", type=int, default=200)
    args = ap.parse_args()
    rng = np.random.default_rng(2026)
    check_metrics_random(args.trials, rng)
    check_metrics_real(args.subjects, rng)
    check_meta(args.trials, rng)
    # Ba et al. Table 5 from Table 4 (CV across the testing methods of one program)
    t4 = {"SQLite": ([21.84, 22.49, 22.61, 22.14, 22.79, 22.68], [1.91, 1.83, 1.70, 1.70, 2.47, 1.59], [1.96, 1.87, 1.42, 2.14, 2.56, 2.94]),
          "DuckDB": ([20.45, 21.47, 21.17, 21.29, 20.99, 20.35], [2.33, 2.55, 2.39, 2.13, 2.64, 1.68], [3.37, 3.82, 3.45, 3.52, 4.31, 5.97])}
    t5 = {"SQLite": (0.02, 0.17, 0.25), "DuckDB": (0.02, 0.15, 0.24)}
    for prog, cols in t4.items():
        check(f"meta CV reproduces Ba Table 5 ({prog}, 2 d.p.)", [round(coefficient_of_variation(c), 2) for c in cols], t5[prog], tol=1e-9)
    print(f"\n{len(FAILS)} failing check(s)" + (": " + ", ".join(FAILS) if FAILS else ""))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
