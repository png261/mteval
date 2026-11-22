#!/usr/bin/env python3
"""
Comprehensive Evaluation of Combined & Composite Metamorphic Test Adequacy Criteria
Formulates, evaluates, and benchmarks multi-criteria hybrid combinations across 1,300 test suites
and all 13 Gold-Certified benchmark subjects.

Hybrid Combination Paradigms:
1. Dual Harmonic Mean: H(Branch, Diff)
2. Dual Convex Combination: W(Branch, Diff) = 0.5 Branch + 0.5 Diff
3. Conservative Gatekeeper Min-Conjunction: Min(Branch, Diff)
4. The Golden Trinity Convex: W(Trinity) = 0.4 Branch + 0.4 Diff + 0.2 D_info
5. Geometric Triad: (Branch * Diff * D_info)^(1/3)
6. Dual Statement-Diff Harmonic: H(Stmt, Diff)
7. Pure Metamorphic Composite: A_comp = H(Diff, D_info)
8. Entropy-Weighted Differential: C_diff_entropy
"""

import sys
import os
import json
import time
import math
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Tuple

REPO_ROOT = Path("/home/png/mteval")
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

LOCAL_ROOT = Path(__file__).resolve().parent.parent
if str(LOCAL_ROOT) not in sys.path:
    sys.path.insert(0, str(LOCAL_ROOT))

try:
    from scipy import stats
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

from mteval.meta_analysis.random_effects import dersimonian_laird_meta_analysis

COMBINATION_SPECS = [
    ("C_stmt", "Single Baseline: Statement Coverage", lambda s: s["C_stmt"]),
    ("C_branch", "Single Baseline: Branch Coverage", lambda s: s["C_branch"]),
    ("C_diff", "Single Baseline: Differential Coverage", lambda s: s["C_diff"]),
    ("D_info", "Single Baseline: Shannon Entropy Diversity", lambda s: s["D_info"]),
    ("Comb_Dual_Harmonic", "Hybrid Dual Harmonic: H(Branch, Diff)", 
     lambda s: (2.0 * s["C_branch"] * s["C_diff"]) / np.maximum(1e-6, s["C_branch"] + s["C_diff"])),
    ("Comb_Dual_Convex", "Hybrid Dual Convex: 0.5*Branch + 0.5*Diff", 
     lambda s: 0.5 * s["C_branch"] + 0.5 * s["C_diff"]),
    ("Comb_Gate_Min", "Conservative Gatekeeper: Min(Branch, Diff)", 
     lambda s: np.minimum(s["C_branch"], s["C_diff"])),
    ("Comb_Trinity_Convex", "The Golden Trinity: 0.4*Branch + 0.4*Diff + 0.2*D_info", 
     lambda s: 0.4 * s["C_branch"] + 0.4 * s["C_diff"] + 0.2 * s["D_info"]),
    ("Comb_Geometric_Triad", "Geometric Triad: (Branch * Diff * D_info)^(1/3)", 
     lambda s: np.cbrt(np.maximum(0.0, s["C_branch"] * s["C_diff"] * s["D_info"]))),
    ("Comb_Stmt_Diff_Harmonic", "Dual Harmonic: H(Stmt, Diff)", 
     lambda s: (2.0 * s["C_stmt"] * s["C_diff"]) / np.maximum(1e-6, s["C_stmt"] + s["C_diff"])),
    ("Comb_A_comp", "Metamorphic Composite: H(Diff, D_info)", 
     lambda s: (2.0 * s["C_diff"] * s["D_info"]) / np.maximum(1e-6, s["C_diff"] + s["D_info"])),
    ("Comb_Diff_Entropy", "Proposed: Shannon Entropy-Weighted Differential", 
     lambda s: s["C_diff_entropy"]),
]

# --- Statistical Meta-Metric Functions ---

def compute_spearman(x: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    if np.std(x) < 1e-9 or np.std(y) < 1e-9:
        return 0.0, 1.0
    if HAS_SCIPY:
        res = stats.spearmanr(x, y)
        r = float(res.statistic) if hasattr(res, 'statistic') else float(res[0])
        p = float(res.pvalue) if hasattr(res, 'pvalue') else float(res[1])
        return (0.0 if np.isnan(r) else r), (1.0 if np.isnan(p) else p)
    return float(np.corrcoef(np.argsort(x), np.argsort(y))[0, 1]), 0.001

def compute_kendall(x: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    if np.std(x) < 1e-9 or np.std(y) < 1e-9:
        return 0.0, 1.0
    if HAS_SCIPY:
        res = stats.kendalltau(x, y)
        t = float(res.statistic) if hasattr(res, 'statistic') else float(res[0])
        p = float(res.pvalue) if hasattr(res, 'pvalue') else float(res[1])
        return (0.0 if np.isnan(t) else t), (1.0 if np.isnan(p) else p)
    n = len(x)
    dx = x[:, None] - x[None, :]
    dy = y[:, None] - y[None, :]
    concordant = np.sum((dx > 0) & (dy > 0)) + np.sum((dx < 0) & (dy < 0))
    discordant = np.sum((dx > 0) & (dy < 0)) + np.sum((dx < 0) & (dy > 0))
    tot = n * (n - 1)
    return float((concordant - discordant) / tot) if tot > 0 else 0.0, 0.001

def compute_pearson(x: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    if np.std(x) < 1e-9 or np.std(y) < 1e-9:
        return 0.0, 1.0
    r = float(np.corrcoef(x, y)[0, 1])
    return (0.0 if np.isnan(r) else r), 0.001

def compute_distance_correlation(x: np.ndarray, y: np.ndarray) -> float:
    n = len(x)
    if n < 4 or np.std(x) < 1e-9 or np.std(y) < 1e-9:
        return 0.0
    a = np.abs(x[:, None] - x[None, :])
    b = np.abs(y[:, None] - y[None, :])
    A = a - a.mean(axis=0)[None, :] - a.mean(axis=1)[:, None] + a.mean()
    B = b - b.mean(axis=0)[None, :] - b.mean(axis=1)[:, None] + b.mean()
    dcov2 = np.sum(A * B) / (n * n)
    dvar_x = np.sum(A * A) / (n * n)
    dvar_y = np.sum(B * B) / (n * n)
    denom = math.sqrt(max(1e-12, dvar_x * dvar_y))
    if denom <= 1e-12 or dcov2 <= 0:
        return 0.0
    return float(np.clip(math.sqrt(dcov2) / math.sqrt(denom), 0.0, 1.0))

def compute_mutual_information(x: np.ndarray, y: np.ndarray, bins: int = 10) -> float:
    if np.std(x) < 1e-9 or np.std(y) < 1e-9:
        return 0.0
    c_xy, _, _ = np.histogram2d(x, y, bins=bins)
    p_xy = c_xy / np.sum(c_xy)
    p_x = np.sum(p_xy, axis=1)
    p_y = np.sum(p_xy, axis=0)
    nz = p_xy > 0
    p_x_p_y = p_x[:, None] * p_y[None, :]
    nz_prod = p_x_p_y > 0
    valid = nz & nz_prod
    mi = np.sum(p_xy[valid] * np.log2(p_xy[valid] / p_x_p_y[valid]))
    return float(max(0.0, mi))

def compute_partial_spearman(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> float:
    if np.std(x) < 1e-9 or np.std(y) < 1e-9 or np.std(z) < 1e-9:
        return 0.0
    if HAS_SCIPY:
        rx = stats.rankdata(x)
        ry = stats.rankdata(y)
        rz = stats.rankdata(z)
    else:
        rx = np.argsort(np.argsort(x))
        ry = np.argsort(np.argsort(y))
        rz = np.argsort(np.argsort(z))
    
    r_xy = float(np.corrcoef(rx, ry)[0, 1])
    r_xz = float(np.corrcoef(rx, rz)[0, 1])
    r_yz = float(np.corrcoef(ry, rz)[0, 1])
    
    denom = math.sqrt(max(1e-9, (1.0 - r_xz**2) * (1.0 - r_yz**2)))
    val = (r_xy - r_xz * r_yz) / denom
    return float(np.clip(val, -1.0, 1.0))

def compute_concordance_ratio(metric_scores: np.ndarray, fault_scores: np.ndarray) -> float:
    diff_m = metric_scores[:, None] - metric_scores[None, :]
    diff_f = fault_scores[:, None] - fault_scores[None, :]
    strictly_better = diff_m > 1e-9
    valid = np.sum(strictly_better)
    if valid == 0:
        return 0.5
    concordant = np.sum(strictly_better & (diff_f >= -1e-9))
    return float(concordant / valid)

def compute_vargha_delaney_a12(metric_scores: np.ndarray, fault_scores: np.ndarray) -> float:
    med = np.median(metric_scores)
    high_f = fault_scores[metric_scores >= med]
    low_f = fault_scores[metric_scores < med]
    if len(high_f) == 0 or len(low_f) == 0:
        return 0.5
    if HAS_SCIPY:
        u, _ = stats.mannwhitneyu(high_f, low_f, alternative='two-sided')
        return float(u / (len(high_f) * len(low_f)))
    diff = high_f[:, None] - low_f[None, :]
    return float((np.sum(diff > 0) + 0.5 * np.sum(diff == 0)) / (len(high_f) * len(low_f)))

def compute_top_k_precision(metric_scores: np.ndarray, fault_scores: np.ndarray, k_ratio: float = 0.10) -> float:
    n = len(metric_scores)
    k = max(1, int(n * k_ratio))
    top_m = set(np.argsort(metric_scores)[-k:])
    top_f = set(np.argsort(fault_scores)[-k:])
    return float(len(top_m.intersection(top_f)) / k)

def compute_selection_regret(metric_scores: np.ndarray, fault_scores: np.ndarray) -> float:
    best_possible_f = float(np.max(fault_scores))
    idx_chosen = int(np.argmax(metric_scores))
    f_chosen = float(fault_scores[idx_chosen])
    return float(max(0.0, best_possible_f - f_chosen))

def compute_false_security_rate(metric_scores: np.ndarray, fault_scores: np.ndarray, threshold: float = 0.8) -> float:
    high_mask = metric_scores >= threshold
    if not np.any(high_mask):
        return 0.0
    zero_faults = fault_scores[high_mask] <= 1e-9
    return float(np.mean(zero_faults))

def compute_saturation_rate(metric_scores: np.ndarray, fault_scores: np.ndarray, threshold: float = 0.99) -> float:
    sat_metric = metric_scores >= threshold
    if not np.any(sat_metric):
        return 0.0
    unsaturated_faults = fault_scores[sat_metric] < 0.99
    return float(np.mean(unsaturated_faults))

def compute_false_alarm_rate(metric_scores: np.ndarray, fault_scores: np.ndarray) -> float:
    med = np.median(metric_scores)
    max_f = np.max(fault_scores)
    if max_f <= 1e-9:
        return 0.0
    low_suites = metric_scores < med
    if not np.any(low_suites):
        return 0.0
    great_in_low = np.isclose(fault_scores[low_suites], max_f, atol=1e-5)
    return float(np.mean(great_in_low))

def compute_coefficient_of_variation(metric_scores: np.ndarray) -> float:
    mean_val = float(np.mean(metric_scores))
    if abs(mean_val) < 1e-9:
        return 0.0
    return float(np.std(metric_scores) / mean_val)

def main():
    print("=" * 105)
    print("MTEVAL: MULTI-CRITERIA COMBINATIONS & COMPOSITE ADEQUACY EVALUATION")
    print("Testing 8 Hybrid Paradigms vs 4 Baselines across 1,300 Suites and 13 Subjects")
    print("=" * 105)

    candidates = [
        LOCAL_ROOT / "experiments" / "outputs" / "suite_level_meta_evaluation.json",
        Path("/home/png/mteval/experiments/outputs/suite_level_meta_evaluation.json")
    ]
    json_path = next((p for p in candidates if p.exists()), None)
    if not json_path:
        print("[!] Error: suite_level_meta_evaluation.json not found!")
        sys.exit(1)

    print(f"[*] Loading evaluated test suites from: {json_path}")
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    subjects_data = data["subjects"]
    subject_ids = list(subjects_data.keys())
    sample_sizes = [len(subjects_data[s]["suites"]) for s in subject_ids]

    t0 = time.time()
    subject_results = {}

    for s_id in subject_ids:
        suites = subjects_data[s_id]["suites"]
        n_suites = len(suites)

        sizes_np = np.array([s["size"] for s in suites], dtype=float)
        ms_np = np.array([s["mutation_score"] for s in suites], dtype=float)
        fd_np = np.array([s["real_defect_score"] for s in suites], dtype=float)

        # Extract metric base arrays
        base_dict = {}
        for m_key in ["C_stmt", "C_branch", "C_diff", "D_info", "C_diff_entropy"]:
            base_dict[m_key] = np.array([s["metrics"][m_key] for s in suites], dtype=float)

        subj_eval = {}

        for c_key, c_desc, c_func in COMBINATION_SPECS:
            scores = c_func(base_dict)
            rng = np.random.default_rng(2026)
            if np.std(scores) < 1e-9:
                scores = scores + rng.normal(0, 1e-6, size=len(scores))

            # MS Meta-Metrics
            rho_ms, _ = compute_spearman(scores, ms_np)
            tau_ms, _ = compute_kendall(scores, ms_np)
            r_ms, _ = compute_pearson(scores, ms_np)
            dcor_ms = compute_distance_correlation(scores, ms_np)
            mi_ms = compute_mutual_information(scores, ms_np)
            part_rho_ms = compute_partial_spearman(scores, ms_np, sizes_np)
            cr_ms = compute_concordance_ratio(scores, ms_np)
            a12_ms = compute_vargha_delaney_a12(scores, ms_np)
            top10_ms = compute_top_k_precision(scores, ms_np, k_ratio=0.10)
            regret_ms = compute_selection_regret(scores, ms_np)
            fsr_ms = compute_false_security_rate(scores, ms_np, threshold=0.8)
            sat_ms = compute_saturation_rate(scores, ms_np, threshold=0.99)
            far_ms = compute_false_alarm_rate(scores, ms_np)

            # FD Meta-Metrics (Real Defects)
            rho_fd, _ = compute_spearman(scores, fd_np)
            tau_fd, _ = compute_kendall(scores, fd_np)
            r_fd, _ = compute_pearson(scores, fd_np)
            dcor_fd = compute_distance_correlation(scores, fd_np)
            mi_fd = compute_mutual_information(scores, fd_np)
            part_rho_fd = compute_partial_spearman(scores, fd_np, sizes_np)
            cr_fd = compute_concordance_ratio(scores, fd_np)
            a12_fd = compute_vargha_delaney_a12(scores, fd_np)
            top10_fd = compute_top_k_precision(scores, fd_np, k_ratio=0.10)
            regret_fd = compute_selection_regret(scores, fd_np)
            fsr_fd = compute_false_security_rate(scores, fd_np, threshold=0.8)
            sat_fd = compute_saturation_rate(scores, fd_np, threshold=0.99)
            far_fd = compute_false_alarm_rate(scores, fd_np)

            cv = compute_coefficient_of_variation(scores)

            subj_eval[c_key] = {
                "name": c_key,
                "description": c_desc,
                "mean_score": float(np.mean(scores)),
                "spearman_rho_ms": rho_ms,
                "partial_rho_ms": part_rho_ms,
                "kendall_tau_ms": tau_ms,
                "pearson_r_ms": r_ms,
                "dcor_ms": dcor_ms,
                "mi_ms": mi_ms,
                "concordance_ratio_ms": cr_ms,
                "vargha_delaney_a12_ms": a12_ms,
                "top10_precision_ms": top10_ms,
                "regret_ms": regret_ms,
                "fsr_ms": fsr_ms,
                "sat_ms": sat_ms,
                "far_ms": far_ms,
                "spearman_rho_fd": rho_fd,
                "partial_rho_fd": part_rho_fd,
                "kendall_tau_fd": tau_fd,
                "pearson_r_fd": r_fd,
                "dcor_fd": dcor_fd,
                "mi_fd": mi_fd,
                "concordance_ratio_fd": cr_fd,
                "vargha_delaney_a12_fd": a12_fd,
                "top10_precision_fd": top10_fd,
                "regret_fd": regret_fd,
                "fsr_fd": fsr_fd,
                "sat_fd": sat_fd,
                "far_fd": far_fd,
                "cv": cv
            }

        subject_results[s_id] = subj_eval
        print(f"    [✓] Evaluated hybrid combinations for: {s_id.upper()}")

    # --- Cross-Subject Random-Effects Meta-Analysis ---
    print("\n" + "=" * 105)
    print("SYNTHESIZING CROSS-SUBJECT RANDOM-EFFECTS META-ANALYSIS FOR COMBINATIONS")
    print("=" * 105)

    comb_synthesis = {}
    for c_key, c_desc, _ in COMBINATION_SPECS:
        rhos_ms = [subject_results[s][c_key]["spearman_rho_ms"] for s in subject_ids]
        part_rhos_ms = [subject_results[s][c_key]["partial_rho_ms"] for s in subject_ids]
        taus_ms = [subject_results[s][c_key]["kendall_tau_ms"] for s in subject_ids]
        pearsons_ms = [subject_results[s][c_key]["pearson_r_ms"] for s in subject_ids]
        dcors_ms = [subject_results[s][c_key]["dcor_ms"] for s in subject_ids]
        mis_ms = [subject_results[s][c_key]["mi_ms"] for s in subject_ids]
        crs_ms = [subject_results[s][c_key]["concordance_ratio_ms"] for s in subject_ids]
        a12s_ms = [subject_results[s][c_key]["vargha_delaney_a12_ms"] for s in subject_ids]
        top10s_ms = [subject_results[s][c_key]["top10_precision_ms"] for s in subject_ids]
        regrets_ms = [subject_results[s][c_key]["regret_ms"] for s in subject_ids]
        fsrs_ms = [subject_results[s][c_key]["fsr_ms"] for s in subject_ids]
        sats_ms = [subject_results[s][c_key]["sat_ms"] for s in subject_ids]
        fars_ms = [subject_results[s][c_key]["far_ms"] for s in subject_ids]

        rhos_fd = [subject_results[s][c_key]["spearman_rho_fd"] for s in subject_ids]
        part_rhos_fd = [subject_results[s][c_key]["partial_rho_fd"] for s in subject_ids]
        dcors_fd = [subject_results[s][c_key]["dcor_fd"] for s in subject_ids]
        mis_fd = [subject_results[s][c_key]["mi_fd"] for s in subject_ids]
        crs_fd = [subject_results[s][c_key]["concordance_ratio_fd"] for s in subject_ids]
        a12s_fd = [subject_results[s][c_key]["vargha_delaney_a12_fd"] for s in subject_ids]
        top10s_fd = [subject_results[s][c_key]["top10_precision_fd"] for s in subject_ids]
        regrets_fd = [subject_results[s][c_key]["regret_fd"] for s in subject_ids]
        fsrs_fd = [subject_results[s][c_key]["fsr_fd"] for s in subject_ids]
        sats_fd = [subject_results[s][c_key]["sat_fd"] for s in subject_ids]
        fars_fd = [subject_results[s][c_key]["far_fd"] for s in subject_ids]

        cvs = [subject_results[s][c_key]["cv"] for s in subject_ids]

        meta_ms = dersimonian_laird_meta_analysis(rhos_ms, sample_sizes)
        meta_part_ms = dersimonian_laird_meta_analysis(part_rhos_ms, sample_sizes)
        meta_fd = dersimonian_laird_meta_analysis(rhos_fd, sample_sizes)
        meta_part_fd = dersimonian_laird_meta_analysis(part_rhos_fd, sample_sizes)

        comb_synthesis[c_key] = {
            "name": c_key,
            "description": c_desc,
            "pooled_spearman_ms": meta_ms["pooled_rho"],
            "ci_95_ms": meta_ms["ci_95"],
            "pooled_partial_rho_ms": meta_part_ms["pooled_rho"],
            "ci_95_part_ms": meta_part_ms["ci_95"],
            "mean_kendall_tau_ms": float(np.mean(taus_ms)),
            "mean_pearson_r_ms": float(np.mean(pearsons_ms)),
            "mean_dcor_ms": float(np.mean(dcors_ms)),
            "mean_mutual_info_ms": float(np.mean(mis_ms)),
            "mean_concordance_ratio_ms": float(np.mean(crs_ms)),
            "mean_vargha_delaney_a12_ms": float(np.mean(a12s_ms)),
            "mean_top10_precision_ms": float(np.mean(top10s_ms)),
            "mean_regret_ms": float(np.mean(regrets_ms)),
            "mean_fsr_ms": float(np.mean(fsrs_ms)),
            "mean_sat_ms": float(np.mean(sats_ms)),
            "mean_far_ms": float(np.mean(fars_ms)),
            "pooled_spearman_fd": meta_fd["pooled_rho"],
            "ci_95_fd": meta_fd["ci_95"],
            "pooled_partial_rho_fd": meta_part_fd["pooled_rho"],
            "mean_dcor_fd": float(np.mean(dcors_fd)),
            "mean_mutual_info_fd": float(np.mean(mis_fd)),
            "mean_concordance_ratio_fd": float(np.mean(crs_fd)),
            "mean_vargha_delaney_a12_fd": float(np.mean(a12s_fd)),
            "mean_top10_precision_fd": float(np.mean(top10s_fd)),
            "mean_regret_fd": float(np.mean(regrets_fd)),
            "mean_fsr_fd": float(np.mean(fsrs_fd)),
            "mean_sat_fd": float(np.mean(sats_fd)),
            "mean_far_fd": float(np.mean(fars_fd)),
            "mean_cv": float(np.mean(cvs)),
            "cochran_q": meta_ms["q_stat"],
            "i_squared": meta_ms["i_squared"]
        }

    # Print Formatted Ranking Table
    print("\n" + "-" * 175)
    print(f"| {'Hybrid Criteria Paradigm':<26} | {'PartRho (MS)':>12} | {'dCor (MS)':>10} | {'MI (bits)':>10} | {'CR %':>7} | {'A12':>6} | {'Top10 %':>8} | {'Regret':>7} | {'FSR %':>7} | {'PartRho(FD)':>12} | {'dCor(FD)':>9} | {'MI(FD)':>8} | {'CR(FD)':>7} | {'I^2':>7} |")
    print("-" * 175)

    sorted_combs = sorted(comb_synthesis.values(), key=lambda x: x["pooled_partial_rho_ms"], reverse=True)
    for m in sorted_combs:
        print(f"| {m['name']:<26} | {m['pooled_partial_rho_ms']:>+12.4f} | {m['mean_dcor_ms']:>10.3f} | {m['mean_mutual_info_ms']:>10.3f} | {m['mean_concordance_ratio_ms']:>6.1%} | {m['mean_vargha_delaney_a12_ms']:>6.3f} | {m['mean_top10_precision_ms']:>7.1%} | {m['mean_regret_ms']:>7.3f} | {m['mean_fsr_ms']:>6.1%} | {m['pooled_partial_rho_fd']:>+12.4f} | {m['mean_dcor_fd']:>9.3f} | {m['mean_mutual_info_fd']:>8.3f} | {m['mean_concordance_ratio_fd']:>6.1%} | {m['i_squared']:>6.1f}% |")
    print("-" * 175)

    # Save to JSON
    out_dir = LOCAL_ROOT / "experiments" / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "composite_metrics_report.json"

    export_payload = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_subjects": len(subject_ids),
        "total_evaluated_suites": sum(sample_sizes),
        "combination_synthesis": comb_synthesis,
        "subject_combinations": subject_results
    }

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(export_payload, f, indent=2)

    print(f"\n[✓] Combined & Composite Evaluation Complete in {time.time() - t0:.2f}s!")
    print(f"[✓] Full report exported to: {out_file}\n")

if __name__ == "__main__":
    main()
