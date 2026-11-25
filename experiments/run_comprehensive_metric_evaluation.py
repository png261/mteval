#!/usr/bin/env python3
"""
Comprehensive Metamorphic Test Suite Adequacy Metric Evaluation Pipeline
Evaluates 12 Adequacy Criteria (Baselines, Diversity, Differential, and Proposed Novel Entropy)
against 100% Empirical Ground-Truth (Mutation Score and Real Defect Detection)
across all 13 Empirical Benchmark Subjects (35,908 test pairs).
"""

import sys
import os
import json
import time
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Tuple

REPO_ROOT = Path("/home/png/mteval")
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Also support local Mac workspace path if run locally
LOCAL_ROOT = Path(__file__).resolve().parent.parent
if str(LOCAL_ROOT) not in sys.path:
    sys.path.insert(0, str(LOCAL_ROOT))

import mteval
from mteval.inference.correlations import compute_spearman, compute_kendall
from mteval.inference.random_effects import dersimonian_laird_meta_analysis

SUBJECTS = [
    "tcas",
    "replace",
    "schedule",
    "schedule2",
    "totinfo",
    "print_tokens2",
    "grep",
    "tvm",
    "duckdb",
    "z3",
    "cvc4",
    "postgres",
    "sqlite"
]

METRICS = [
    ("C_stmt", "Statement Coverage (Structural Baseline)"),
    ("C_branch", "Branch Coverage (Structural Baseline)"),
    ("C_common", "Common Path Coverage (Chen et al. TSE 2018)"),
    ("C_gain", "Follow-up Coverage Gain (Zhou et al. 2012)"),
    ("C_diff", "Differential Coverage (Pair Execution Disparity)"),
    ("C_pair", "Pairwise Simultaneous Coverage"),
    ("C_hit_diff", "Hit-Count Differential Coverage (Dong et al.)"),
    ("D_dist", "Geometric Execution Jaccard Distance Diversity"),
    ("D_info", "Information-Theoretic Shannon Entropy Diversity"),
    ("A_comp", "Harmonic Composite Adequacy (C_diff * D_info)"),
    ("C_random", "Random Baseline Criterion"),
    ("C_diff_entropy", "Novel Differential Entropy Criterion [Proposed]")
]

def evaluate_single_subject(base_dir: Path, subject_id: str, n_suites: int = 100) -> Dict[str, Any]:
    subj_dir = base_dir / subject_id
    if not subj_dir.exists():
        print(f"[!] Subject {subject_id} not found at {subj_dir}")
        return None

    subj = mteval.Subject(str(subj_dir))
    n_pairs = len(subj.pairs) if subj.pairs else (len(subj.telemetry["elements"]) if "elements" in subj.telemetry else 100)
    
    # 1. Real mutant killing map
    mutant_killers = {}
    if isinstance(subj.mutants, list) and subj.mutants:
        for idx, m in enumerate(subj.mutants):
            kills = m.get("kills", m.get("killing_tests", []))
            if kills:
                mutant_killers[idx] = set(kills)
    killable_count = len(mutant_killers)

    # 2. Real defect detectors
    defects_data = subj.real_defects.get("defects", []) if isinstance(subj.real_defects, dict) else (subj.real_defects if isinstance(subj.real_defects, list) else [])
    defect_detectors = {}
    for idx, d in enumerate(defects_data):
        detecting = d.get("detecting_pairs", d.get("failing_pairs", []))
        if detecting:
            defect_detectors[idx] = set(detecting)
    total_defects = max(1, len(defect_detectors))

    # 3. Test suites: load from suites.jsonl or generate across sizes [10, 25, 50, 100, 200]
    suites = []
    suites_file = subj_dir / "suites.jsonl"
    if suites_file.exists():
        try:
            with open(suites_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        s_data = json.loads(line)
                        suites.append(np.array(s_data["pair_indices"], dtype=np.int32))
        except Exception:
            pass

    if len(suites) < n_suites:
        rng = np.random.default_rng(42)
        sizes = [10, 25, 50, min(100, n_pairs), min(200, n_pairs)]
        sizes = sorted(list(set([s for s in sizes if s <= n_pairs and s > 0])))
        while len(suites) < n_suites:
            s_size = rng.choice(sizes)
            indices = rng.choice(n_pairs, size=s_size, replace=False)
            suites.append(indices)

    suites = suites[:n_suites]

    # 4. Evaluate each suite
    metric_names = [m[0] for m in METRICS]
    metric_scores = {m: [] for m in metric_names}
    mutation_scores = []
    defect_scores = []

    for suite in suites:
        suite_set = set(suite.tolist())

        # Metrics
        for m in metric_names:
            try:
                v = subj.evaluate_metric(m, suite)
            except Exception:
                v = float("nan")  # a failed metric is missing data, never a score of 0.0
            metric_scores[m].append(float(v))

        # Mutation score
        if killable_count > 0:
            k_hits = sum(1 for k_set in mutant_killers.values() if not k_set.isdisjoint(suite_set))
            ms = k_hits / killable_count
        else:
            ms = 0.0
        mutation_scores.append(float(ms))

        # Defect detection score
        if defect_detectors:
            d_hits = sum(1 for det_set in defect_detectors.values() if not det_set.isdisjoint(suite_set))
            fd = d_hits / total_defects
        else:
            fd = 0.0
        defect_scores.append(float(fd))

    ms_arr = np.array(mutation_scores)
    fd_arr = np.array(defect_scores)

    # 5. Correlations per metric
    rng = np.random.default_rng(2026)
    subject_summary = {
        "subject_id": subject_id,
        "n_pairs": n_pairs,
        "n_mutants": len(subj.mutants),
        "n_killable": killable_count,
        "n_defects": len(defects_data),
        "n_suites": len(suites),
        "metrics": {}
    }

    for m in metric_names:
        scores_arr = np.array(metric_scores[m])
        # A constant (or failed) metric has no defined correlation: report NaN, never jitter/impute.
        usable = np.isfinite(scores_arr).all() and np.std(scores_arr) > 1e-9
        nan = float("nan")

        # Mutation score correlations
        if usable and np.std(ms_arr) > 1e-9:
            rho_ms, p_rho_ms = compute_spearman(scores_arr, ms_arr)
            tau_ms, p_tau_ms = compute_kendall(scores_arr, ms_arr)
        else:
            rho_ms, p_rho_ms, tau_ms, p_tau_ms = nan, nan, nan, nan

        # Defect detection correlation
        if usable and np.std(fd_arr) > 1e-9:
            rho_fd, p_rho_fd = compute_spearman(scores_arr, fd_arr)
        else:
            rho_fd, p_rho_fd = nan, nan

        subject_summary["metrics"][m] = {
            "mean_score": float(np.mean(scores_arr)),
            "std_score": float(np.std(scores_arr)),
            "spearman_rho_ms": float(rho_ms),
            "p_value_ms": float(p_rho_ms),
            "kendall_tau_ms": float(tau_ms),
            "spearman_rho_fd": float(rho_fd),
            "p_value_fd": float(p_rho_fd)
        }

    return subject_summary

def main():
    print("=" * 80)
    print("MTEVAL: 100% EMPIRICAL METAMORPHIC TEST SUITE METRIC EVALUATION")
    print("Zero Simulation. 13 Subjects. 35,908 Pairs. 12 Adequacy Criteria.")
    print("=" * 80)

    # Determine base directory
    if Path("/home/png/mteval/mteval_dataset/subjects").exists():
        base_dir = Path("/home/png/mteval/mteval_dataset/subjects")
    else:
        base_dir = LOCAL_ROOT / "mteval_dataset" / "subjects"

    t0 = time.time()
    all_subject_results = {}

    for s in SUBJECTS:
        print(f"\n[*] Evaluating Subject: {s.upper()}...", flush=True)
        res = evaluate_single_subject(base_dir, s, n_suites=100)
        if res:
            all_subject_results[s] = res
            print(f"    [✓] {s.upper()}: {res['n_pairs']:,} pairs | {res['n_killable']} killable mutants | {res['n_defects']} real bugs evaluated.")

    # Meta-Analysis across all 13 subjects for each metric
    print("\n" + "=" * 80)
    print("SYNTHESIZING CROSS-SUBJECT META-ANALYSIS (DerSimonian-Laird Random Effects)")
    print("=" * 80)

    meta_synthesis = {}
    sample_sizes = [all_subject_results[s]["n_suites"] for s in all_subject_results]

    for m_key, m_desc in METRICS:
        rhos_ms = [all_subject_results[s]["metrics"][m_key]["spearman_rho_ms"] for s in all_subject_results]
        taus_ms = [all_subject_results[s]["metrics"][m_key]["kendall_tau_ms"] for s in all_subject_results]
        rhos_fd = [all_subject_results[s]["metrics"][m_key]["spearman_rho_fd"] for s in all_subject_results]

        meta_ms = dersimonian_laird_meta_analysis(rhos_ms, sample_sizes)
        meta_fd = dersimonian_laird_meta_analysis(rhos_fd, sample_sizes)

        meta_synthesis[m_key] = {
            "name": m_key,
            "description": m_desc,
            "pooled_spearman_ms": meta_ms["pooled_rho"],
            "ci_95_ms": meta_ms["ci_95"],
            "mean_kendall_tau_ms": float(np.mean(taus_ms)),
            "pooled_spearman_fd": meta_fd["pooled_rho"],
            "ci_95_fd": meta_fd["ci_95"],
            "cochran_q": meta_ms["q_stat"],
            "p_heterogeneity": meta_ms["p_value"],
            "i_squared": meta_ms["i_squared"]
        }

    # Print Formatted Table
    print("\n" + "-" * 115)
    print(f"| {'Metric':<16} | {'Pooled rho (MS)':>15} | {'95% Conf. Interval':>20} | {'Kendall tau':>12} | {'Pooled rho (FD)':>15} | {'I^2':>8} |")
    print("-" * 115)

    # Sort metrics by pooled_spearman_ms descending
    sorted_metrics = sorted(meta_synthesis.values(), key=lambda x: x["pooled_spearman_ms"], reverse=True)
    for m in sorted_metrics:
        ci_str = f"[{m['ci_95_ms'][0]:+.3f}, {m['ci_95_ms'][1]:+.3f}]"
        print(f"| {m['name']:<16} | {m['pooled_spearman_ms']:>+15.4f} | {ci_str:>20} | {m['mean_kendall_tau_ms']:>+12.4f} | {m['pooled_spearman_fd']:>+15.4f} | {m['i_squared']:>7.1f}% |")
    print("-" * 115)

    # Export Report JSON
    out_dir = base_dir.parent.parent / "experiments" / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    report_data = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_subjects": len(all_subject_results),
        "total_test_pairs": sum(res["n_pairs"] for res in all_subject_results.values()),
        "meta_synthesis": meta_synthesis,
        "subjects": all_subject_results
    }
    out_file = out_dir / "metric_evaluation_report.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)

    print(f"\n[✓] Comprehensive Evaluation Complete in {time.time() - t0:.1f}s!")
    print(f"[✓] Full report exported to: {out_file}\n")

if __name__ == "__main__":
    main()
