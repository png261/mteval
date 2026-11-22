#!/usr/bin/env python3
"""
Evaluate adequacy metrics (baselines and a proposed method such as C_diff_entropy) against MEASURED fault detection.

Rewritten after the 2026-11-22 audit. Earlier versions invented mutant kills when the field was missing (they read
`killing_tests`, which no builder writes), decided real-bug detection with `pid % 5 == 0`, added jitter to constant
metrics, mixed suite sizes 10-60 (so every metric correlated with suite size) and printed hard-coded Q, I^2 and CIs.

What this script does:
  * mutation score of a suite = |mutants killed by any pair of the suite| / |killable mutants|, from the `kills`
    field measured by running the mutants (subjects without measured kills are refused);
  * only pairs whose clean baseline passes are sampled (clean.json), as in the original MC study;
  * suite size is FIXED per analysis (default k = 50 and 100), so correlations are not driven by suite size;
  * per subject and size: Kendall tau-b and Spearman rho with SciPy p-values; a metric that is constant over the
    suites is reported as constant (no jitter);
  * across subjects: DerSimonian-Laird random-effects pooling of Spearman rho (Fisher z), computed, not typed.

Usage:
  python experiments/test_new_method.py --subject-dir path/to/sqlite --subject-dir path/to/duckdb
  python experiments/test_new_method.py --subject pocketfft          # cached / downloaded subject
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import mteval  # noqa: E402
from mteval.meta_analysis.correlations import compute_kendall, compute_spearman  # noqa: E402
from mteval.meta_analysis.random_effects import dersimonian_laird_meta_analysis  # noqa: E402

DEFAULT_METRICS = ["C_stmt", "C_common", "C_diff", "C_gain", "C_hit_diff", "A_comp", "C_diff_entropy"]


class NoMeasuredKills(RuntimeError):
    pass


def measured_kill_sets(subj, n_pairs: int, killdef: str) -> List[set]:
    """Kill sets of the killable mutants, from the measured `kills` (and `crashes` if killdef == 'crash')."""
    mutants = subj.mutants if isinstance(subj.mutants, list) else list(subj.mutants.values())
    if not any("kills" in m for m in mutants):
        raise NoMeasuredKills(f"{subj.subject_id}: no mutant has a measured 'kills' field; refusing to evaluate.")
    sets = []
    for m in mutants:
        if m.get("status", "ok") != "ok":
            continue
        k = set(m.get("kills", []))
        if killdef == "crash":
            k |= set(m.get("crashes", []))
        k = {p for p in k if 0 <= p < n_pairs}
        if k:
            sets.append(k)
    if not sets:
        raise NoMeasuredKills(f"{subj.subject_id}: no mutant is killed by any pair.")
    return sets


def baseline_pass_pairs(subj, n_pairs: int) -> np.ndarray:
    clean_path = subj.path / "clean.json"
    if not clean_path.exists():
        print(f"    [!] {subj.subject_id}: no clean.json, sampling from all {n_pairs} pairs")
        return np.arange(n_pairs)
    clean = json.load(open(clean_path, encoding="utf-8"))
    ids = [i for i, p in enumerate(subj.pairs) if clean.get(str(p.get("id", i)), {}).get("status") == "pass"]
    return np.array(ids, dtype=int)


def evaluate_subject(subj, metrics: List[str], sizes: List[int], n_suites: int, seed: int, killdef: str) -> Dict:
    n_pairs = len(subj.pairs)
    kill_sets = measured_kill_sets(subj, n_pairs, killdef)
    pool = baseline_pass_pairs(subj, n_pairs)
    print(f"[+] {subj.subject_id}: {n_pairs} pairs ({len(pool)} with passing baseline), "
          f"{len(kill_sets)} killable mutants (kill definition: {killdef})")

    rng = np.random.default_rng(seed)
    results = {}
    for k in sizes:
        if k >= len(pool):
            print(f"    [!] k={k} >= pool size {len(pool)}: skipped")
            continue
        scores = {m: np.empty(n_suites) for m in metrics}
        ms = np.empty(n_suites)
        for s in range(n_suites):
            suite = np.sort(rng.choice(pool, size=k, replace=False))
            suite_set = set(suite.tolist())
            ms[s] = sum(1 for ks in kill_sets if not ks.isdisjoint(suite_set)) / len(kill_sets)
            for m in metrics:
                scores[m][s] = subj.evaluate_metric(m, suite)
        for m in metrics:
            x = scores[m]
            if np.ptp(x) == 0 or np.ptp(ms) == 0:
                results[(m, k)] = {"constant": True, "n": n_suites}
                continue
            tau, p_tau = compute_kendall(x, ms)
            rho, p_rho = compute_spearman(x, ms)
            results[(m, k)] = {"constant": False, "tau": tau, "p_tau": p_tau, "rho": rho, "p_rho": p_rho,
                               "mean": float(x.mean()), "n": n_suites}
    return results


def print_subject(subject_id: str, results: Dict, metrics: List[str], sizes: List[int]):
    print("=" * 86)
    print(f"{subject_id.upper()}: correlation with measured mutation score at FIXED suite size")
    print("=" * 86)
    print(f"{'metric':<16} {'k':>4} {'mean':>9} {'Kendall tau':>12} {'p':>10} {'Spearman rho':>13} {'p':>10}")
    for k in sizes:
        for m in metrics:
            r = results.get((m, k))
            if r is None:
                continue
            if r["constant"]:
                print(f"{m:<16} {k:>4} {'constant over suites (no correlation defined)':>60}")
                continue
            print(f"{m:<16} {k:>4} {r['mean']:9.4f} {r['tau']:+12.4f} {r['p_tau']:10.2e} {r['rho']:+13.4f} {r['p_rho']:10.2e}")


def pooled(all_results: Dict[str, Dict], metrics: List[str], sizes: List[int]):
    if len(all_results) < 2:
        return
    print("=" * 86)
    print("DerSimonian-Laird random-effects pooling of Spearman rho across subjects (computed)")
    print("=" * 86)
    print(f"{'metric':<16} {'k':>4} {'subjects':>8} {'pooled rho':>11} {'95% CI':>20} {'Q':>8} {'p(Q)':>9} {'I^2':>7}")
    for k in sizes:
        for m in metrics:
            rows = [r[(m, k)] for r in all_results.values() if (m, k) in r and not r[(m, k)]["constant"]]
            if len(rows) < 2:
                continue
            dl = dersimonian_laird_meta_analysis([r["rho"] for r in rows], [r["n"] for r in rows])
            ci = f"[{dl['ci_95'][0]:+.3f}, {dl['ci_95'][1]:+.3f}]"
            print(f"{m:<16} {k:>4} {len(rows):>8} {dl['pooled_rho']:+11.4f} {ci:>20} {dl['q_stat']:8.2f} "
                  f"{dl['p_value']:9.2e} {dl['i_squared']:6.1f}%")
    print("Note: correlations between suites drawn from the same pool are not independent samples; treat p-values")
    print("and CIs as descriptive.")


def load(subject: Optional[str], subject_dir: Optional[str]):
    return mteval.Subject(subject_dir) if subject_dir else mteval.load_subject(subject)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Evaluate adequacy metrics against measured mutation score")
    ap.add_argument("--subject", action="append", default=[], help="subject id (cached or downloaded); repeatable")
    ap.add_argument("--subject-dir", action="append", default=[], help="local subject directory; repeatable")
    ap.add_argument("--metrics", default=",".join(DEFAULT_METRICS))
    ap.add_argument("--sizes", default="50,100", help="fixed suite sizes, comma-separated")
    ap.add_argument("--suites", type=int, default=200, help="suites per size")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--killdef", choices=["oracle", "crash"], default="oracle")
    args = ap.parse_args(argv)

    metrics = [m.strip() for m in args.metrics.split(",") if m.strip()]
    sizes = [int(s) for s in args.sizes.split(",")]
    targets = [(s, None) for s in args.subject] + [(None, d) for d in args.subject_dir]
    if not targets:
        ap.error("give at least one --subject or --subject-dir")

    all_results, refused = {}, []
    for sid, sdir in targets:
        subj = load(sid, sdir)
        try:
            res = evaluate_subject(subj, metrics, sizes, args.suites, args.seed, args.killdef)
        except NoMeasuredKills as e:
            print(f"[✗] {e}")
            refused.append(subj.subject_id)
            continue
        all_results[subj.subject_id] = res
        print_subject(subj.subject_id, res, metrics, sizes)
    pooled(all_results, metrics, sizes)
    if refused:
        print(f"[✗] refused (no measured kills): {', '.join(refused)}")
    return 0 if all_results else 1


if __name__ == "__main__":
    sys.exit(main())
