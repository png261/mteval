#!/usr/bin/env python3
"""
Q1-Q3 evaluation, TV2 scope: metamorphic / differential / distance metrics scored with the
decision / diagnostic / dispersion meta-metrics (plus Kendall tau for the ranking).

Shared group setup (report Bang 2): k = 25 pairs per suite, 100 random suites per subject,
seed = 0, ground truth = MS_mt (MR-violation kills on valid mutants).
--k 100 is the robustness check used in the report. --gt picks the kill matrix (default strict-reached, agreed with nhóm 1
on 03/12; --gt kill reproduces the runs before that date).

Run from code/:
    python experiments/run_q1q3_tv2.py [--subjects replace totinfo tcas sqlite duckdb] [--k 25]
        [--suites 100] [--seed 0] [--gt MS_mt] [--out experiments/outputs/q1q3_tv2]

Outputs (git-ignored):
    results.csv          one row per (subject, suite, metric): score and ground truth
    q2_per_subject.csv   one row per (subject, metric): Kendall tau + every TV2 meta-metric
    q1_status.csv        OK / Thieu per (metric, subject) with the reason
    meta_status.csv      per meta-metric: how many (subject, metric) cells are finite
    meta_redundancy.csv  Spearman correlation between meta-metrics across (subject, metric) cells
    metric_redundancy.csv  |Kendall tau| between metrics' suite scores, per subject
    run_info.json        dataset versions (md5 of the package manifest), parameters, timings
"""
import argparse
import hashlib
import json
import time
import warnings
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from mteval.core.subject import Subject
from mteval.meta_metrics import META_METRICS, kendall_tau, max_attainable_tau
from mteval.meta_metrics.decision.fault_revelation import revelation_lift
from mteval.metrics.base import get_metric

TV2_METRICS = [
    "MC_line", "MC_branch", "MC_func", "MC_perMR", "MC_pairmean",
    "C_diff", "C_diff_entropy", "C_pair", "C_sub",
    "BCMD", "BFHD", "BFMD", "SCMD", "SFHD", "SFMD",
    "ED_cosine", "ED_jaccard", "ED_weighted", "ED_edit",
]
TV2_GROUPS = ("decision", "diagnostic", "dispersion")
TV2_META = [n for n, m in META_METRICS.items() if m.group in TV2_GROUPS]


GT_CHOICES = ("strict-reached", "strict", "kill")


def gt_kill_matrix(tel, gt):
    """Kill matrix (valid mutants x pairs) used as ground truth. Mutants without a 'mutant_reached' flag count as reached."""
    n_mut = len(tel["kill_matrix"])
    keep = np.asarray(tel.get("mutant_valid", np.ones(n_mut, bool)), bool)
    if gt == "strict-reached":
        keep = keep & np.asarray(tel.get("mutant_reached", np.ones(n_mut, bool)), bool)
    key = "kill_matrix" if gt == "kill" else "kill_matrix_strict"
    return np.asarray(tel[key], bool)[keep]


def suites_for(pool: np.ndarray, k: int, n_suites: int, seed: int) -> list:
    """Suites of k pairs drawn uniformly from `pool` (the valid pairs: clean.json status "pass")."""
    rng = np.random.default_rng(seed)
    return [np.sort(rng.choice(pool, size=min(k, len(pool)), replace=False)) for _ in range(n_suites)]


def manifest_md5(subject: Subject) -> str:
    p = subject.path / "MANIFEST.sha256"
    return hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else "n/a"


def meta_row(scores: np.ndarray, gt: np.ndarray, revealed: np.ndarray) -> dict:
    ok = np.isfinite(scores) & np.isfinite(gt)
    row = {"n_valid_suites": int(ok.sum()), "score_mean": float(np.nanmean(scores)) if ok.any() else np.nan,
           "score_std": float(np.nanstd(scores)) if ok.any() else np.nan,
           "constant_scores": bool(ok.any() and np.nanstd(scores[ok]) < 1e-12)}
    if ok.sum() < 3:
        row.update({"kendall_tau": np.nan, "kendall_p": np.nan, **{m: np.nan for m in TV2_META}})
        return row
    s, f = scores[ok], gt[ok]
    row["kendall_tau"], row["kendall_p"] = kendall_tau(s, f)
    for name in TV2_META:
        try:
            row[name] = float(META_METRICS[name].func(s, f, None))
        except Exception as e:  # recorded, not fatal
            row[name] = np.nan
            row[f"{name}_error"] = str(e)
    # project check: Chekam-style lift per mutant (suite x mutant matrix) instead of one binary label per suite
    row["fault_revelation_lift_per_mutant"] = revelation_lift(s, revealed[ok], 0.10)
    return row


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subjects", nargs="+", default=["replace", "totinfo", "tcas", "sqlite", "duckdb"])
    ap.add_argument("--k", type=int, default=25)
    ap.add_argument("--suites", type=int, default=100)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--gt", default="MS_mt")
    ap.add_argument("--gt-matrix", choices=GT_CHOICES, default="strict-reached", help="ground truth: strict-reached = kill_matrix_strict on valid mutants that some pair reaches (group convention, nhóm 1, 03/12); strict = kill_matrix_strict on valid mutants; kill = kill_matrix on valid mutants (runs before 03/12)")
    ap.add_argument("--out", type=Path, default=Path("experiments/outputs/q1q3_tv2"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    results, per_subject, status, info = [], [], [], {"params": vars(args) | {"out": str(args.out)}, "subjects": {}}
    for sid in args.subjects:
        t0 = time.time()
        with warnings.catch_warnings(record=True) as load_w:
            warnings.simplefilter("always")
            subj = Subject(sid)
        tel = subj.telemetry
        n_pool = len(tel["mr_ids"])
        clean = json.loads((subj.path / "clean.json").read_text())
        valid_pool = np.array([i for i in range(n_pool) if str(clean.get(str(i), {}).get("status", "pass")) == "pass"])
        suites = suites_for(valid_pool, args.k, args.suites, args.seed)
        kill = gt_kill_matrix(tel, args.gt_matrix)
        # MS_mt (or --gt) on the chosen kill matrix: every kept mutant counts as valid
        gt_tel = dict(tel, kill_matrix=kill, mutant_valid=np.ones(len(kill), bool))
        gt_tel.pop("minimal_mask", None)
        gt = np.array([get_metric(args.gt).compute(s, gt_tel) for s in suites])
        revealed = np.stack([kill[:, s].any(axis=1) for s in suites])  # (suites, valid mutants)
        hit = revealed[:, revealed.any(axis=0)].mean(axis=0)  # per killable-by-some-suite mutant: share of suites killing it
        info["subjects"][sid] = {"path": str(subj.path), "manifest_md5": manifest_md5(subj), "n_pairs": n_pool,
                                 "n_mutants": int(tel["kill_matrix"].shape[0]),
                                 "load_warnings": [str(w.message) for w in load_w],
                                 "gt_mean": float(np.mean(gt)), "gt_std": float(np.std(gt)),
                                 "gt_distinct_values": int(len(np.unique(gt))),
                                 "max_attainable_tau": max_attainable_tau(gt),
                                 "mutants_killed_by_some_suite": int(len(hit)),
                                 "share_killed_by_every_suite": float(np.mean(hit >= 1.0)) if len(hit) else 0.0,
                                 "share_killed_by_5_95pct_suites": float(np.mean((hit > 0.05) & (hit < 0.95))) if len(hit) else 0.0,
                                 "timings_s": {}}
        for m in TV2_METRICS:
            t1 = time.time()
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                try:
                    sc = np.array([get_metric(m).compute(s, tel) for s in suites], dtype=float)
                    err = ""
                except Exception as e:
                    sc, err = np.full(len(suites), np.nan), f"{type(e).__name__}: {e}"
            msgs = sorted({str(x.message) for x in w if "nan" in str(x.message).lower() or "no '" in str(x.message)})
            info["subjects"][sid]["timings_s"][m] = round(time.time() - t1, 2)
            for i, v in enumerate(sc):
                results.append({"subject": sid, "suite": i, "metric": m, "score": v, "gt": gt[i]})
            row = {"subject": sid, "metric": m, **meta_row(sc, gt, revealed)}
            per_subject.append(row)
            finite = int(np.isfinite(sc).sum())
            if finite == len(sc) and not row["constant_scores"]:
                st, note = "OK", ""
            elif finite == len(sc):
                st, note = "OK", "score constant over the 100 suites"
            else:
                st, note = "Thiếu", err or "; ".join(msgs) or f"{len(sc) - finite} NaN suites"
            status.append({"metric": m, "subject": sid, "status": st, "note": note})
        print(f"[+] {sid}: {n_pool} pairs, gt mean {np.mean(gt):.3f}, {time.time() - t0:.0f}s")

    res = pd.DataFrame(results)
    q2 = pd.DataFrame(per_subject)
    res.to_csv(args.out / "results.csv", index=False)
    q2.to_csv(args.out / "q2_per_subject.csv", index=False)
    pd.DataFrame(status).to_csv(args.out / "q1_status.csv", index=False)

    # meta-metric health: how often defined, and how they relate across (subject, metric) cells
    cols = ["kendall_tau"] + TV2_META + ["fault_revelation_lift_per_mutant"]
    ms = [{"meta_metric": c, "group": META_METRICS[c].group if c in META_METRICS else ("association" if c == "kendall_tau" else "project_check"),
           "finite_cells": int(np.isfinite(q2[c]).sum()), "total_cells": len(q2),
           "distinct_values": int(q2[c].dropna().round(6).nunique())} for c in cols]
    pd.DataFrame(ms).to_csv(args.out / "meta_status.csv", index=False)
    red = q2[cols].corr(method="spearman")
    red.to_csv(args.out / "meta_redundancy.csv")

    pairs = []
    for sid, g in res.groupby("subject"):
        wide = g.pivot(index="suite", columns="metric", values="score")
        for a, b in combinations(TV2_METRICS, 2):
            x, y = wide[a].to_numpy(), wide[b].to_numpy()
            ok = np.isfinite(x) & np.isfinite(y)
            if ok.sum() >= 3 and np.std(x[ok]) > 0 and np.std(y[ok]) > 0:
                pairs.append({"subject": sid, "metric_a": a, "metric_b": b,
                              "tau": float(stats.kendalltau(x[ok], y[ok]).statistic),
                              "identical": bool(np.allclose(x[ok], y[ok]))})
    pd.DataFrame(pairs).to_csv(args.out / "metric_redundancy.csv", index=False)
    with open(args.out / "run_info.json", "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2, default=str)
    print(f"[+] wrote {args.out}")


if __name__ == "__main__":
    main()
