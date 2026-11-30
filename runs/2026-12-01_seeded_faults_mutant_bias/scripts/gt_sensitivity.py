#!/usr/bin/env python3
"""Does the choice of ground truth change what the meta-evaluation concludes about the metrics? Read-only.

Usage: gt_sensitivity.py OUT_DIR NAME=PKG_DIR[,CORE_FILTER_JSON] [...]
  env MTEVAL_SRC = the code/ folder of the mteval repo (main @4dc2086); SUITES (default 500), SUITES_MR (200),
  K (25), BOOT (1000).

Setup as Nhóm 2 (report Q1-Q3 of 29/11/2026) and slide 7 of the second group report: suites of K valid pairs drawn at
random without replacement. Cross-MR design: SUITES suites from all valid pairs (seed 0). Within-MR design: SUITES_MR
suites per MR from the valid pairs of that MR (seed 1000 + MR index); tau is averaged over the MRs. Metric scores come
from the mteval package itself (Subject.evaluate_metric). Ground truths of a suite:
  G1 MS_mt      fraction of valid mutants killed (the ground truth of Nhóm 2 and of the slides)
  G2 MS_min     the same over the dynamic minimal mutant set (Ammann et al. 2014; = MS_mt_min of the package)
  G3 MS_dedup   one mutant per distinct kill set
  G4 MS_core    only mutants without an unstable cell and without a timeout in the 5-run re-check of 28/11 (SIR)
  G5 MS_default only mutants of Mull's cxx_default operators (SIR; the DBMS packages are cxx_default already)
  G6 MS_opbal   mean over operators of the fraction of that operator's mutants killed (each operator weighs the same)
  G7 MS_strict  kill cells that are not crash/timeout cells (kill_matrix_strict of the library)
  G8 FD_seeded  fraction of the SIR seeded faults detected (faults/v<N>.json)
For every (design, ground truth, metric): Kendall tau-b, bootstrap 95 % CI over suites, and delta-tau against C_stmt
with a paired bootstrap CI. A ground truth that takes one value on every suite gives no tau (NaN).
Outputs: OUT_DIR/sensitivity_long.csv (appended per subject), sens_<name>.json, scores_<name>.npz."""
import csv
import json
import os
import sys
import time
import warnings

import numpy as np
from scipy import stats

sys.path.insert(0, os.environ.get("MTEVAL_SRC", "src_main/code"))
from mteval.core.subject import Subject  # noqa: E402

METRICS = ["C_stmt", "C_branch", "MC_line", "MC_branch", "mc_hit", "BCMD", "ED_jaccard", "MTcov", "C_diff",
           "D_info", "D_exec"]
BASE = "C_stmt"
K = int(os.environ.get("K", "25"))
N_CROSS = int(os.environ.get("SUITES", "500"))
N_MR = int(os.environ.get("SUITES_MR", "200"))
BOOT = int(os.environ.get("BOOT", "1000"))
GTS = ["G1_MS_mt", "G2_MS_min", "G3_MS_dedup", "G4_MS_core", "G5_MS_default", "G6_MS_opbal", "G7_MS_strict",
       "G8_FD_seeded"]
CXX_DEFAULT = {"cxx_pre_inc_to_pre_dec", "cxx_post_inc_to_post_dec", "cxx_minus_to_noop", "cxx_add_to_sub",
               "cxx_sub_to_add", "cxx_mul_to_div", "cxx_div_to_mul", "cxx_rem_to_div", "cxx_eq_to_ne", "cxx_ne_to_eq",
               "cxx_le_to_gt", "cxx_lt_to_ge", "cxx_ge_to_lt", "cxx_gt_to_le", "cxx_le_to_lt", "cxx_lt_to_le",
               "cxx_ge_to_gt", "cxx_gt_to_ge"}


def jl(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def tau(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3 or np.ptp(x[ok]) == 0 or np.ptp(y[ok]) == 0:
        return float("nan")
    return float(stats.kendalltau(x[ok], y[ok]).statistic)


def ground_truths(subj, pkg, core_file):
    tel = subj.telemetry
    kill = np.asarray(tel["kill_matrix"], bool)
    strict = np.asarray(tel["kill_matrix_strict"], bool)
    valid = np.asarray(tel.get("mutant_valid", np.ones(kill.shape[0], bool)), bool)
    recs = subj._mutant_records()
    assert len(recs) == kill.shape[0], "mutant records and kill matrix differ"
    mids = [r.get("mid", i) for i, r in enumerate(recs)]
    ops = np.array([r.get("op", "?") for r in recs])
    killed_pool = kill.any(axis=1) & valid
    # G2: library minimal set; G3: first mutant of every distinct kill set
    minimal = np.asarray(tel["minimal_mask"], bool) & valid
    seen, dedup = set(), np.zeros(kill.shape[0], bool)
    for i in np.flatnonzero(killed_pool):
        key = np.flatnonzero(kill[i]).tobytes()
        if key not in seen:
            seen.add(key)
            dedup[i] = True
    masks = {"G1_MS_mt": valid, "G2_MS_min": minimal, "G3_MS_dedup": dedup}
    notes = {}
    if core_file and os.path.exists(core_file):
        core_ids = set(jl(core_file)["rest"]["ids"])
        masks["G4_MS_core"] = valid & np.array([int(m) in core_ids for m in mids])
        notes["G4_MS_core"] = f"{int(masks['G4_MS_core'].sum())} of {int(valid.sum())} mutants (stable, no timeout)"
    # cxx_default membership from the operator name (Mull docs); the tcas package's own flag agrees on every mutant
    flags = [r.get("cxx_default") for r in recs]
    by_name = np.array([o in CXX_DEFAULT for o in ops])
    assert all(f is None or bool(f) == b for f, b in zip(flags, by_name)), "cxx_default field vs operator name"
    if (valid & ~by_name).any():  # some mutants are outside cxx_default (SIR, cxx_all); else G5 would equal G1
        masks["G5_MS_default"] = valid & by_name
        notes["G5_MS_default"] = (f"{int(masks['G5_MS_default'].sum())} cxx_default mutants "
                                  f"({'package field' if any(f is not None for f in flags) else 'from operator names'})")
    else:
        notes["G5_MS_default"] = "every mutant is cxx_default: G5 is the same as G1"
    op_groups = {o: valid & (ops == o) for o in sorted(set(ops)) if (killed_pool & (ops == o)).any()}
    faults = []
    fdir = os.path.join(pkg, "faults")
    if os.path.isdir(fdir):
        n_pool = kill.shape[1]
        for f in sorted(os.listdir(fdir)):
            fr = jl(os.path.join(fdir, f))
            if fr.get("version", f[:-5]) == "orig":
                continue
            row = np.zeros(n_pool, bool)
            row[[int(x) for x in fr.get("kills", fr.get("killed", [])) if 0 <= int(x) < n_pool]] = True
            faults.append(row)
    F = np.array(faults, bool) if faults else None
    if F is not None:
        notes["G8_FD_seeded"] = f"{len(faults)} seeded faults, {int(F.any(axis=1).sum())} detected by the pool"

    def gt(suite):
        out = {g: np.nan for g in GTS}
        ks = kill[:, suite].any(axis=1)
        for g, m in masks.items():
            out[g] = ks[m].sum() / m.sum() if m.sum() else np.nan
        out["G6_MS_opbal"] = float(np.mean([ks[m].sum() / m.sum() for m in op_groups.values()])) if op_groups else np.nan
        out["G7_MS_strict"] = strict[:, suite].any(axis=1)[valid].sum() / valid.sum()
        out["G8_FD_seeded"] = F[:, suite].any(axis=1).mean() if F is not None else np.nan
        return out
    info = {"mutants": int(kill.shape[0]), "valid_mutants": int(valid.sum()), "killed_by_pool": int(killed_pool.sum()),
            "minimal": int(minimal.sum()), "dedup": int(dedup.sum()), "operators_with_kills": len(op_groups),
            "strict_killed_by_pool": int((strict.any(axis=1) & valid).sum()), "notes": notes}
    return gt, info


def boot_ci(values_by_part, b, rng):
    """values_by_part: list of (metric_scores, gt_values) per part (1 for cross, one per MR).
    -> (tau averaged over parts, CI lo, CI hi, bootstrap samples)."""
    point = np.nanmean([tau(m, g) for m, g in values_by_part])
    samples = np.empty(b)
    for i in range(b):
        ts = []
        for m, g in values_by_part:
            idx = rng.integers(0, len(m), len(m))
            ts.append(tau(m[idx], g[idx]))
        samples[i] = np.nanmean(ts) if np.isfinite(ts).any() else np.nan
    fin = samples[np.isfinite(samples)]
    lo, hi = (np.quantile(fin, [.025, .975]) if len(fin) > 10 else (np.nan, np.nan))
    return float(point), float(lo), float(hi), samples


def run(name, pkg, core_file, out):
    t0 = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        subj = Subject(pkg)
    clean = jl(os.path.join(pkg, "clean.json"))
    n_pool = subj._pool_size()
    valid_pairs = np.array(sorted(int(k) for k, v in clean.items()
                                  if str(v.get("status", "")).lower() == "pass" and int(k) < n_pool))
    mr_ids = subj.telemetry.get("mr_ids")
    gt, info = ground_truths(subj, pkg, core_file)
    rng0 = np.random.default_rng(0)  # one generator for all suites, as draw_suites() of Nhóm 2's scripts
    designs = {"cross": [rng0.choice(valid_pairs, K, replace=False) for _ in range(N_CROSS)]}
    if mr_ids is not None:
        for i, m in enumerate(sorted(set(mr_ids[valid_pairs]))):
            pool = valid_pairs[mr_ids[valid_pairs] == m]
            if len(pool) >= 2 * K:
                rng = np.random.default_rng(1000 + i)
                designs[f"mr:{m}"] = [rng.choice(pool, K, replace=False) for _ in range(N_MR)]
    scores, gts = {}, {}
    for d, suites in designs.items():
        per_suite = [gt(s) for s in suites]
        gts[d] = {g: np.array([v[g] for v in per_suite], float) for g in GTS}
        scores[d] = {}
        for met in METRICS:
            vals = np.full(len(suites), np.nan)
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    for j, s in enumerate(suites):
                        vals[j] = float(subj.evaluate_metric(met, s))
            except Exception as e:  # keep going; the metric is reported as not computable
                print(f"  [{name}] {d} {met}: {type(e).__name__}: {e}", flush=True)
            scores[d][met] = vals
        print(f"  [{name}] design {d}: {len(suites)} suites scored ({time.time() - t0:.0f}s)", flush=True)
    # library MS_mt must equal G1 (checks the reading of the kill data)
    chk = designs["cross"][:20]
    lib = np.array([subj.evaluate_metric("MS_mt", s) for s in chk])
    assert np.allclose(lib, gts["cross"]["G1_MS_mt"][:20], equal_nan=True), "G1 differs from the library's MS_mt"
    rows, summary = [], {"subject": name, "package": pkg, "k": K, "suites_cross": N_CROSS, "suites_per_mr": N_MR,
                         "boot": BOOT, "info": info, "designs": {}}
    parts_of = {"cross": ["cross"], "within": [d for d in designs if d.startswith("mr:")]}
    for design, parts in parts_of.items():
        if not parts:
            continue
        dsum = {"parts": parts, "gt": {}}
        for g in GTS:
            g_parts = [gts[p][g] for p in parts]
            uniq = [int(len(np.unique(x[np.isfinite(x)]))) for x in g_parts]
            if all(u <= 1 for u in uniq):
                dsum["gt"][g] = {"defined": False, "unique_values": uniq}
                continue
            # every metric is resampled with the same seed, so all metrics see the same bootstrap suites: the
            # difference of two metrics' samples is a paired bootstrap of their delta-tau
            res, samples = {}, {}
            for met in METRICS:
                pv = [(scores[p][met], gts[p][g]) for p in parts]
                t, lo, hi, samples[met] = boot_ci(pv, BOOT, np.random.default_rng(20261201))
                res[met] = {"tau": t, "lo": lo, "hi": hi}
            for met in METRICS:
                d = samples[met] - samples[BASE]
                fin = d[np.isfinite(d)]
                res[met]["dtau"] = res[met]["tau"] - res[BASE]["tau"]
                res[met]["dlo"], res[met]["dhi"] = (map(float, np.quantile(fin, [.025, .975])) if len(fin) > 10
                                                    else (float("nan"), float("nan")))
            order = sorted((m for m in METRICS if np.isfinite(res[m]["tau"])), key=lambda m: -res[m]["tau"])
            g1 = gts[parts[0]]["G1_MS_mt"]
            dsum["gt"][g] = {"defined": True, "unique_values": uniq, "tau_with_G1": float(np.nanmean(
                [tau(gts[p][g], gts[p]["G1_MS_mt"]) for p in parts])), "ranking": order, "metrics": res}
            for met in METRICS:
                r = res[met]
                rows.append([name, design, g, met, r["tau"], r["lo"], r["hi"], r["dtau"], r["dlo"], r["dhi"],
                             order.index(met) + 1 if met in order else ""])
        # agreement of the metric rankings with the G1 ranking
        ref = dsum["gt"].get("G1_MS_mt", {})
        if ref.get("defined"):
            for g, v in dsum["gt"].items():
                if v.get("defined"):
                    a = [ref["metrics"][m]["tau"] for m in METRICS]
                    b = [v["metrics"][m]["tau"] for m in METRICS]
                    v["ranking_tau_vs_G1"] = tau(a, b)
                    v["same_top_as_G1"] = (v["ranking"][:1] == ref["ranking"][:1])
        summary["designs"][design] = dsum
    summary["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(out, f"sens_{name}.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
    np.savez_compressed(os.path.join(out, f"scores_{name}.npz"),
                        **{f"{d}|{m}": v for d in scores for m, v in scores[d].items()},
                        **{f"{d}|{g}": v for d in gts for g, v in gts[d].items()})
    newfile = not os.path.exists(os.path.join(out, "sensitivity_long.csv"))
    with open(os.path.join(out, "sensitivity_long.csv"), "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if newfile:
            w.writerow(["subject", "design", "ground_truth", "metric", "tau", "lo", "hi", "dtau_vs_C_stmt", "dlo",
                        "dhi", "rank"])
        w.writerows(rows)
    print(f"[{name}] done in {time.time() - t0:.0f}s", flush=True)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for arg in sys.argv[2:]:
        name, rest = arg.split("=", 1)
        pkg, _, core = rest.partition(",")
        run(name, pkg, core or None, out)


if __name__ == "__main__":
    main()
