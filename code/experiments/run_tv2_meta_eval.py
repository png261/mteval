#!/usr/bin/env python3
"""
TV2 deep evaluation: how the decision / diagnostic / dispersion meta-metrics behave on the
metamorphic / differential / distance metrics, per subject, per MR scenario, per suite size.

MR scenarios (suites are drawn uniformly from the valid pairs, clean.json status "pass", of the chosen MRs):
    m = 1      one MR only ("Within-MR")          one cell per MR
    m = 2, 3   a combination of 2 (3) MRs         every combination, at most --max-combos per m
    m = all    every MR of the subject, pairs drawn uniformly from all their valid pairs
    X:dirichlet  Cross-MR as in docs/PROTOCOL.md and the week-2 report: per suite, MR shares ~ Dirichlet(1, ..., 1), then
               a multinomial split of the k pairs over the MRs (each MR drawn without replacement)
Within-MR as in the week-2 report = one Kendall tau over the pooled suites of all m = 1 cells of a (subject, k, seed);
it is computed in analyze_tv2_meta_eval.py from suites.csv.gz (the per-MR average is kept as a sensitivity check).
Suite sizes --k (default 25 100), seeds --seeds (default 0 1), --suites suites per cell (default 200).
Ground truth (--gt, default strict-reached as agreed in the team): MS_mt on kill_matrix_strict (an MR violation that is
not also a crash), counting only valid mutants that some pair reaches. --gt kill reproduces the runs before 03/12.

Besides the TV2 metrics, three control "metrics" calibrate the meta-metrics:
    CTRL_oracle  = MS_mt itself      (a perfect metric: every meta-metric should give its best value)
    CTRL_anti    = 1 - MS_mt         (a perfectly wrong metric: worst value)
    CTRL_noise   = uniform noise     (uninformative: neutral value)

Meta-metrics per (subject, scenario, k, seed, metric): Kendall tau-b and p, the 10 TV2 meta-metrics
from the registry, fault revelation lift computed per mutant (Chekam et al. ICSE 2017: P(killed | top 10%
suites) - P(killed | any suite), averaged over mutants some suite kills), max attainable tau, and tau
conditional on line coverage (Kendall partial tau, as the "tau | cov" check of the group report).

Run from code/:
    python experiments/run_tv2_meta_eval.py [--subjects ...] [--out experiments/outputs/tv2_meta_eval] [--jobs 5]
Outputs (git-ignored): suites.csv.gz (per-suite scores), meta.csv (one row per cell x metric), run_info.json.
"""
import argparse
import hashlib
import json
import time
import warnings
import zlib
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

TV2_METRICS = ["MC_line", "MC_branch", "MC_func", "MC_perMR", "MC_pairmean", "C_diff", "C_diff_entropy", "C_pair", "C_sub",
               "BCMD", "BFHD", "BFMD", "SCMD", "SFHD", "SFMD", "ED_cosine", "ED_jaccard", "ED_weighted"]
BASELINES = ["C_line"]  # line coverage (TV1): the reference for the RQ1 delta-tau (analyze_tv2_rq1_rq2.py)
CONTROLS = ["CTRL_oracle", "CTRL_anti", "CTRL_noise"]
KEYS = ("lines", "branches", "functions", "line_counts", "branch_counts")  # the last two exist in packages >= 03/12


GT_CHOICES = ("strict-reached", "strict", "kill")


def gt_kill_matrix(tel, gt):
    """Kill matrix (valid mutants x pairs) used as ground truth. Mutants without a 'mutant_reached' flag count as reached."""
    from mteval.metrics.fault._mutation import drop_excluded_pairs
    n_mut = len(tel["kill_matrix"])
    keep = np.asarray(tel.get("mutant_valid", np.ones(n_mut, bool)), bool)
    if gt == "strict-reached":
        keep = keep & np.asarray(tel.get("mutant_reached", np.ones(n_mut, bool)), bool)
    key = "kill_matrix" if gt == "kill" else "kill_matrix_strict"
    return drop_excluded_pairs(np.asarray(tel[key], bool), tel)[keep]


def scenarios(mrs, max_combos, rng):
    out = []
    sizes = sorted({1, 2, 3, len(mrs)} & set(range(1, len(mrs) + 1)))
    for m in sizes:
        combos = list(combinations(mrs, m))
        if len(combos) > max_combos:
            combos = [combos[i] for i in sorted(rng.choice(len(combos), max_combos, replace=False))]
        for c in combos:
            label = "X:all" if m == len(mrs) else f"M{m}:" + "+".join(c)
            out.append((m if m < len(mrs) else "all", label, list(c)))
    out.append(("dirichlet", "X:dirichlet", list(mrs)))
    return out


def draw_suites(label, combo, valid_pair, mr, k, n_suites, rng):
    """Suites of k valid pairs for one scenario (see the module docstring)."""
    if label == "X:dirichlet":
        pools = [np.flatnonzero(valid_pair & (mr == m)) for m in combo]
        out = []
        for _ in range(n_suites):
            cnt = rng.multinomial(k, rng.dirichlet(np.ones(len(pools))))
            cnt = np.minimum(cnt, [len(q) for q in pools])
            out.append(np.sort(np.concatenate([rng.choice(q, c, replace=False) for q, c in zip(pools, cnt) if c])))
        return out
    pool = np.flatnonzero(valid_pair & np.isin(mr, combo))
    return [np.sort(rng.choice(pool, size=min(k, len(pool)), replace=False)) for _ in range(n_suites)]


def partial_tau(x, y, z):
    t = lambda a, b: stats.kendalltau(a, b).statistic
    txy, txz, tyz = t(x, y), t(x, z), t(y, z)
    if any(np.isnan(v) for v in (txy, txz, tyz)) or abs(txz) >= 1 - 1e-9 or abs(tyz) >= 1 - 1e-9:
        return np.nan
    return (txy - txz * tyz) / np.sqrt((1 - txz ** 2) * (1 - tyz ** 2))


def meta_values(s, gt, revealed, cov, META):
    from mteval.meta_metrics import kendall_tau, max_attainable_tau
    from mteval.meta_metrics.decision.fault_revelation import revelation_lift
    ok = np.isfinite(s)
    row = {"n": int(ok.sum()), "score_mean": float(np.mean(s[ok])) if ok.any() else np.nan,
           "score_std": float(np.std(s[ok])) if ok.any() else np.nan, "score_distinct": int(len(np.unique(s[ok])))}
    if ok.sum() < 5:
        return row
    s, f, r, c = s[ok], gt[ok], revealed[ok], cov[ok]
    row["kendall_tau"], row["kendall_p"] = kendall_tau(s, f)
    for name, mm in META.items():
        row[name] = float(mm.func(s, f, None))
    row["lift_per_mutant"] = revelation_lift(s, r, 0.10)
    row["max_attainable_tau"] = max_attainable_tau(f)
    row["tau_given_cov"] = partial_tau(s, f, c)
    return row


def run_subject(sid, ks, seeds, n_suites, max_combos, gt_mode="strict-reached", only=None, shard=None):
    warnings.filterwarnings("ignore")
    from mteval.core.subject import Subject
    from mteval.meta_metrics import META_METRICS
    from mteval.metrics.base import get_metric
    META = {n: m for n, m in META_METRICS.items() if m.group in ("decision", "diagnostic", "dispersion")}
    t0 = time.time()
    subj = Subject(sid)
    tel = subj.telemetry
    clean = json.loads((subj.path / "clean.json").read_text())
    n_pool = len(tel["mr_ids"])
    valid_pair = np.array([str(clean.get(str(i), {}).get("status", "pass")) == "pass" for i in range(n_pool)])
    mr = np.asarray(tel["mr_ids"]).astype(str)
    mrs = sorted(set(mr))
    kill = gt_kill_matrix(tel, gt_mode)
    names = [m for m in TV2_METRICS + BASELINES if only is None or m in only]
    metrics = {m: get_metric(m) for m in names}
    rng_sc = np.random.default_rng(2026)
    rows, suite_rows = [], []
    info = {"path": str(subj.path), "manifest_md5": hashlib.md5((subj.path / "MANIFEST.sha256").read_bytes()).hexdigest(),
            "n_pairs": n_pool, "n_valid_pairs": int(valid_pair.sum()), "n_gt_mutants": int(kill.shape[0]), "gt": gt_mode,
            "mrs": mrs, "cells": []}
    for idx, (m_size, label, combo) in enumerate(scenarios(mrs, max_combos, rng_sc)):
        if shard is not None and idx % shard[1] != shard[0]:
            continue  # another shard runs this scenario
        if not np.isin(mr, combo)[tel["ground_truth_pairs"]].any():
            continue  # Z3 SAE alone: the ground truth leaves out its kills, so MS is 0 for every suite
        for k in ks:
            for seed in seeds:
                rng = np.random.default_rng([seed, k, zlib.crc32(label.encode())])
                suites = draw_suites(label, combo, valid_pair, mr, k, n_suites, rng)
                gt = np.empty(n_suites)
                cov = np.empty(n_suites)
                revealed = np.empty((n_suites, kill.shape[0]), bool)
                scores = {m: np.empty(n_suites) for m in names}
                for i, s in enumerate(suites):
                    sub = {key: np.asarray(tel[key][s]) for key in KEYS if key in tel}  # load the suite's rows once
                    if "count_resolution" in tel:
                        sub["count_resolution"] = tel["count_resolution"]
                    sub["mr_ids"] = mr[s]
                    local = np.arange(len(s))
                    revealed[i] = kill[:, s].any(axis=1)
                    gt[i] = revealed[i].mean()
                    cov[i] = float(np.any(sub["lines"] > 0, axis=(0, 1)).mean())
                    for name, met in metrics.items():
                        scores[name][i] = met.compute(local, sub)
                noise_rng = np.random.default_rng([seed, k, 7])
                scores["CTRL_oracle"] = gt.copy()
                scores["CTRL_anti"] = 1.0 - gt
                scores["CTRL_noise"] = noise_rng.random(n_suites)
                base = {"subject": sid, "m": str(m_size), "scenario": label, "k": k, "seed": seed}
                hit = revealed[:, revealed.any(axis=0)].mean(axis=0) if revealed.any() else np.zeros(0)
                cell = {**base, "gt_mean": float(gt.mean()), "gt_std": float(gt.std()), "gt_distinct": int(len(np.unique(gt))),
                        "cov_mean": float(cov.mean()), "n_mutants_killed_by_some_suite": int(len(hit)),
                        "share_killed_by_every_suite": float(np.mean(hit >= 1)) if len(hit) else np.nan,
                        "share_killed_by_5_95pct": float(np.mean((hit > 0.05) & (hit < 0.95))) if len(hit) else np.nan}
                info["cells"].append(cell)
                for name, sc in scores.items():
                    rows.append({**base, "metric": name, **meta_values(sc, gt, revealed, cov, META),
                                 **{c: cell[c] for c in ("gt_mean", "gt_std", "gt_distinct", "share_killed_by_every_suite")}})
                    for i in range(n_suites):
                        suite_rows.append((sid, label, k, seed, i, name, sc[i], gt[i], cov[i]))
        print(f"  [{sid}] {label} done ({time.time() - t0:.0f}s)", flush=True)
    info["seconds"] = round(time.time() - t0)
    return sid, rows, suite_rows, info


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subjects", nargs="+", default=["tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2", "grep", "sqlite", "duckdb", "z3"])
    ap.add_argument("--k", type=int, nargs="+", default=[25, 100])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1])
    ap.add_argument("--suites", type=int, default=200)
    ap.add_argument("--max-combos", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=5)
    ap.add_argument("--shard", default=None, metavar="I/N",
                    help="run only scenarios with index %% N == I (0-based); start N processes with I = 0..N-1 and combine with merge_tv2_runs.py")
    ap.add_argument("--metrics", nargs="+", choices=TV2_METRICS + BASELINES, default=None,
                    help="compute only these metrics (plus the CTRL_* controls); merge into a full run with merge_tv2_runs.py --patch")
    ap.add_argument("--gt", choices=GT_CHOICES, default="strict-reached", help="ground truth: strict-reached = kill_matrix_strict on valid mutants that some pair reaches (group convention, 03/12); strict = kill_matrix_strict on valid mutants; kill = kill_matrix on valid mutants (runs before 03/12)")
    ap.add_argument("--out", type=Path, default=Path("experiments/outputs/tv2_meta_eval"))
    args = ap.parse_args()
    shard = tuple(int(x) for x in args.shard.split("/")) if args.shard else None
    assert shard is None or 0 <= shard[0] < shard[1], "--shard I/N needs 0 <= I < N"
    args.out.mkdir(parents=True, exist_ok=True)
    all_rows, all_suites, info = [], [], {"params": {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(args).items()},
                                          "dataset": "Zenodo 24424157 (v1-preview draft)", "subjects": {}}
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        futs = [ex.submit(run_subject, s, args.k, args.seeds, args.suites, args.max_combos, args.gt, args.metrics, shard) for s in args.subjects]
        for f in futs:
            sid, rows, srows, inf = f.result()
            all_rows += rows
            all_suites += srows
            info["subjects"][sid] = inf
            print(f"[+] {sid}: {inf['seconds']}s, {len(inf['cells'])} cells", flush=True)
    pd.DataFrame(all_rows).to_csv(args.out / "meta.csv", index=False)
    pd.DataFrame(all_suites, columns=["subject", "scenario", "k", "seed", "suite", "metric", "score", "gt", "cov"]).to_csv(
        args.out / "suites.csv.gz", index=False)
    (args.out / "run_info.json").write_text(json.dumps(info, indent=2, default=str))
    print(f"[+] wrote {args.out}")


if __name__ == "__main__":
    main()
