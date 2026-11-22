#!/usr/bin/env python3
"""
Ultimate Metamorphic Test Suite Meta-Metrics Evaluation Pipeline
Computes the complete exhaustive taxonomy of Meta-Metrics across 1,300 test suites
and all 13 Gold-Certified benchmark subjects.

Taxonomy of Evaluated Meta-Metrics:
1. Association & Non-Linear:
   - Spearman rank correlation (rho)
   - Kendall rank tau (tau)
   - Pearson linear r (r)
   - Distance Correlation (dCor)
   - Mutual Information (MI, bits)
2. Confounder Control:
   - Size-Controlled Partial Spearman (rho_partial)
3. Comparative Hypothesis Testing:
   - Paired Delta-tau vs C_stmt baseline (Delta-tau)
   - Paired Bootstrap 95% Confidence Interval
   - Empirical bootstrap p-value
   - Holm-Bonferroni Family-Wise Error Rate Adjusted p-value
4. Practical Decision & Selection:
   - Pairwise Concordance Ratio (CR)
   - Vargha-Delaney Effect Size (A12)
   - Top-10% Selection Precision (Top10)
   - Selection Regret (Regret)
5. Safety, Blindness & Efficiency:
   - False Security Rate (FSR_80)
   - Premature Saturation Rate (R_sat)
   - False Alarm / Waste Rate (FAR)
   - Dynamic Coefficient of Variation (CV)
6. Cross-Domain Meta-Analysis:
   - DerSimonian-Laird Random-Effects Pooling across 13 domains
   - Cochran's Q, p-heterogeneity, Higgins' I^2, between-study tau^2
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

METRICS = [
    ("C_stmt", "Statement Coverage (Structural Baseline)"),
    ("C_branch", "Branch Coverage (Structural Baseline)"),
    ("C_common", "Common Path Coverage (Chen et al. TSE 2018)"),
    ("C_gain", "Follow-up Coverage Gain (Zhou et al. 2012)"),
    ("C_diff", "Differential Coverage (Pair Disparity)"),
    ("C_pair", "Pairwise Simultaneous Coverage"),
    ("C_hit_diff", "Hit-Count Differential Coverage (Dong et al.)"),
    ("D_dist", "Geometric Execution Jaccard Distance Diversity"),
    ("D_info", "Shannon Entropy Diversity"),
    ("A_comp", "Harmonic Composite Adequacy (C_diff * D_info)"),
    ("C_random", "Random Selection Baseline"),
    ("C_diff_entropy", "Novel Differential Entropy Criterion [Proposed]")
]

# --- Meta-Metric Computation Functions ---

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
    """Distance Correlation (dCor) detecting general non-linear dependencies."""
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
    """Information-Theoretic Mutual Information I(X; Y) in bits."""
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
    """Size-Controlled Partial Spearman Rank Correlation."""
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

def compute_paired_delta_tau_bootstrap(
    m_scores: np.ndarray,
    base_scores: np.ndarray,
    fault_scores: np.ndarray,
    n_boot: int = 500
) -> Tuple[float, List[float], float]:
    """Paired difference in Kendall's tau (Delta-tau = tau_m - tau_base) with 95% Bootstrap CI."""
    tau_m, _ = compute_kendall(m_scores, fault_scores)
    tau_b, _ = compute_kendall(base_scores, fault_scores)
    delta_tau = float(tau_m - tau_b)

    n = len(m_scores)
    rng = np.random.default_rng(2026)
    deltas = []
    for _ in range(n_boot):
        idx = rng.choice(n, size=n, replace=True)
        t_m, _ = compute_kendall(m_scores[idx], fault_scores[idx])
        t_b, _ = compute_kendall(base_scores[idx], fault_scores[idx])
        deltas.append(t_m - t_b)

    deltas_np = np.array(deltas)
    ci_low = float(np.percentile(deltas_np, 2.5))
    ci_high = float(np.percentile(deltas_np, 97.5))
    p_val = float(min(1.0, 2.0 * min(np.mean(deltas_np <= 0), np.mean(deltas_np >= 0))))
    return delta_tau, [ci_low, ci_high], p_val

def compute_concordance_ratio(metric_scores: np.ndarray, fault_scores: np.ndarray) -> float:
    """Pairwise Concordance Ratio P(Fault(A) >= Fault(B) | Metric(A) > Metric(B))."""
    diff_m = metric_scores[:, None] - metric_scores[None, :]
    diff_f = fault_scores[:, None] - fault_scores[None, :]
    strictly_better = diff_m > 1e-9
    valid = np.sum(strictly_better)
    if valid == 0:
        return 0.5
    concordant = np.sum(strictly_better & (diff_f >= -1e-9))
    return float(concordant / valid)

def compute_vargha_delaney_a12(metric_scores: np.ndarray, fault_scores: np.ndarray) -> float:
    """Vargha-Delaney A12 effect size comparing top-half vs bottom-half adequacy suites."""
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
    """Top-10% Selection Precision / Hit Rate."""
    n = len(metric_scores)
    k = max(1, int(n * k_ratio))
    top_m = set(np.argsort(metric_scores)[-k:])
    top_f = set(np.argsort(fault_scores)[-k:])
    return float(len(top_m.intersection(top_f)) / k)

def compute_selection_regret(metric_scores: np.ndarray, fault_scores: np.ndarray) -> float:
    """Selection Regret: max(Fault) - Fault(Suite chosen by Metric max)."""
    best_possible_f = float(np.max(fault_scores))
    idx_chosen = int(np.argmax(metric_scores))
    f_chosen = float(fault_scores[idx_chosen])
    return float(max(0.0, best_possible_f - f_chosen))

def compute_false_security_rate(metric_scores: np.ndarray, fault_scores: np.ndarray, threshold: float = 0.8) -> float:
    """False Security Rate: Fraction of suites with Adequacy >= 80% that caught 0 faults."""
    high_mask = metric_scores >= threshold
    if not np.any(high_mask):
        return 0.0
    zero_faults = fault_scores[high_mask] <= 1e-9
    return float(np.mean(zero_faults))

def compute_saturation_rate(metric_scores: np.ndarray, fault_scores: np.ndarray, threshold: float = 0.99) -> float:
    """Premature Saturation Rate: Fraction of suites reaching 100% adequacy with incomplete fault detection."""
    sat_metric = metric_scores >= threshold
    if not np.any(sat_metric):
        return 0.0
    unsaturated_faults = fault_scores[sat_metric] < 0.99
    return float(np.mean(unsaturated_faults))

def compute_false_alarm_rate(metric_scores: np.ndarray, fault_scores: np.ndarray) -> float:
    """False Alarm / Waste Rate: Fraction of suites with Adequacy < median that reached max faults."""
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
    """Coefficient of variation (sigma / mu)."""
    mean_val = float(np.mean(metric_scores))
    if abs(mean_val) < 1e-9:
        return 0.0
    return float(np.std(metric_scores) / mean_val)

def holm_bonferroni_correction(p_values: List[float]) -> List[float]:
    """Applies Holm-Bonferroni correction to a list of p-values to control FWER."""
    m = len(p_values)
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        adj_p = min(1.0, (m - rank) * p)
        running_max = max(running_max, adj_p)
        adjusted[orig_idx] = running_max
    return adjusted

# --- Main Evaluation Pipeline ---

def main():
    print("=" * 100)
    print("MTEVAL: ULTIMATE EXHAUSTIVE META-METRICS EVALUATION")
    print("Zero Simulation. 13 Subjects. 1,300 Suites. Full Meta-Metric Battery.")
    print("=" * 100)

    # Load evaluated suites from suite_level_meta_evaluation.json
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

    metric_names = [m[0] for m in METRICS]
    subjects_data = data["subjects"]
    subject_ids = list(subjects_data.keys())
    sample_sizes = [len(subjects_data[s]["suites"]) for s in subject_ids]

    t0 = time.time()
    subject_meta_metrics = {}

    for s_id in subject_ids:
        s_obj = subjects_data[s_id]
        suites = s_obj["suites"]
        n_suites = len(suites)

        sizes_np = np.array([s["size"] for s in suites], dtype=float)
        ms_np = np.array([s["mutation_score"] for s in suites], dtype=float)
        fd_np = np.array([s["real_defect_score"] for s in suites], dtype=float)

        metric_arrays = {}
        for m in metric_names:
            metric_arrays[m] = np.array([s["metrics"][m] for s in suites], dtype=float)

        base_stmt_scores = metric_arrays["C_stmt"]

        subj_eval = {}
        delta_p_vals_ms = []
        delta_p_vals_fd = []

        for m in metric_names:
            scores = metric_arrays[m]
            rng = np.random.default_rng(2026)
            if np.std(scores) < 1e-9:
                scores = scores + rng.normal(0, 1e-6, size=len(scores))

            # 1. Association
            rho_ms, _ = compute_spearman(scores, ms_np)
            tau_ms, _ = compute_kendall(scores, ms_np)
            r_ms, _ = compute_pearson(scores, ms_np)
            dcor_ms = compute_distance_correlation(scores, ms_np)
            mi_ms = compute_mutual_information(scores, ms_np)

            rho_fd, _ = compute_spearman(scores, fd_np)
            tau_fd, _ = compute_kendall(scores, fd_np)
            r_fd, _ = compute_pearson(scores, fd_np)
            dcor_fd = compute_distance_correlation(scores, fd_np)
            mi_fd = compute_mutual_information(scores, fd_np)

            # 2. Confounder Control
            part_rho_ms = compute_partial_spearman(scores, ms_np, sizes_np)
            part_rho_fd = compute_partial_spearman(scores, fd_np, sizes_np)

            # 3. Paired Delta-tau vs C_stmt
            d_tau_ms, ci_d_tau_ms, p_d_tau_ms = compute_paired_delta_tau_bootstrap(scores, base_stmt_scores, ms_np)
            d_tau_fd, ci_d_tau_fd, p_d_tau_fd = compute_paired_delta_tau_bootstrap(scores, base_stmt_scores, fd_np)
            delta_p_vals_ms.append(p_d_tau_ms)
            delta_p_vals_fd.append(p_d_tau_fd)

            # 4. Decision & Selection
            cr_ms = compute_concordance_ratio(scores, ms_np)
            cr_fd = compute_concordance_ratio(scores, fd_np)
            a12_ms = compute_vargha_delaney_a12(scores, ms_np)
            a12_fd = compute_vargha_delaney_a12(scores, fd_np)
            top10_ms = compute_top_k_precision(scores, ms_np, k_ratio=0.10)
            top10_fd = compute_top_k_precision(scores, fd_np, k_ratio=0.10)
            regret_ms = compute_selection_regret(scores, ms_np)
            regret_fd = compute_selection_regret(scores, fd_np)

            # 5. Safety, Blindness & Dispersion
            fsr_ms = compute_false_security_rate(scores, ms_np, threshold=0.8)
            fsr_fd = compute_false_security_rate(scores, fd_np, threshold=0.8)
            sat_ms = compute_saturation_rate(scores, ms_np, threshold=0.99)
            sat_fd = compute_saturation_rate(scores, fd_np, threshold=0.99)
            far_ms = compute_false_alarm_rate(scores, ms_np)
            far_fd = compute_false_alarm_rate(scores, fd_np)
            cv = compute_coefficient_of_variation(scores)

            subj_eval[m] = {
                "spearman_rho_ms": rho_ms,
                "kendall_tau_ms": tau_ms,
                "pearson_r_ms": r_ms,
                "dcor_ms": dcor_ms,
                "mi_ms": mi_ms,
                "partial_rho_ms": part_rho_ms,
                "delta_tau_ms": d_tau_ms,
                "ci_delta_tau_ms": ci_d_tau_ms,
                "p_raw_delta_ms": p_d_tau_ms,
                "concordance_ratio_ms": cr_ms,
                "vargha_delaney_a12_ms": a12_ms,
                "top10_precision_ms": top10_ms,
                "regret_ms": regret_ms,
                "fsr_ms": fsr_ms,
                "sat_ms": sat_ms,
                "far_ms": far_ms,
                "spearman_rho_fd": rho_fd,
                "kendall_tau_fd": tau_fd,
                "pearson_r_fd": r_fd,
                "dcor_fd": dcor_fd,
                "mi_fd": mi_fd,
                "partial_rho_fd": part_rho_fd,
                "delta_tau_fd": d_tau_fd,
                "ci_delta_tau_fd": ci_d_tau_fd,
                "p_raw_delta_fd": p_d_tau_fd,
                "concordance_ratio_fd": cr_fd,
                "vargha_delaney_a12_fd": a12_fd,
                "top10_precision_fd": top10_fd,
                "regret_fd": regret_fd,
                "fsr_fd": fsr_fd,
                "sat_fd": sat_fd,
                "far_fd": far_fd,
                "cv": cv
            }

        # Apply Holm-Bonferroni correction across criteria
        adj_p_ms = holm_bonferroni_correction(delta_p_vals_ms)
        adj_p_fd = holm_bonferroni_correction(delta_p_vals_fd)
        for idx, m in enumerate(metric_names):
            subj_eval[m]["p_adjusted_delta_ms"] = float(adj_p_ms[idx])
            subj_eval[m]["p_adjusted_delta_fd"] = float(adj_p_fd[idx])

        subject_meta_metrics[s_id] = subj_eval
        print(f"    [✓] Processed all meta-metrics for: {s_id.upper()}")

    # --- Cross-Subject Meta-Analysis Synthesis ---
    print("\n" + "=" * 100)
    print("CROSS-SUBJECT META-ANALYSIS & EXHAUSTIVE META-METRICS SYNTHESIS")
    print("=" * 100)

    meta_synthesis = {}
    for m_key, m_desc in METRICS:
        rhos_ms = [subject_meta_metrics[s][m_key]["spearman_rho_ms"] for s in subject_ids]
        taus_ms = [subject_meta_metrics[s][m_key]["kendall_tau_ms"] for s in subject_ids]
        pearsons_ms = [subject_meta_metrics[s][m_key]["pearson_r_ms"] for s in subject_ids]
        dcors_ms = [subject_meta_metrics[s][m_key]["dcor_ms"] for s in subject_ids]
        mis_ms = [subject_meta_metrics[s][m_key]["mi_ms"] for s in subject_ids]
        part_rhos_ms = [subject_meta_metrics[s][m_key]["partial_rho_ms"] for s in subject_ids]
        deltas_ms = [subject_meta_metrics[s][m_key]["delta_tau_ms"] for s in subject_ids]
        crs_ms = [subject_meta_metrics[s][m_key]["concordance_ratio_ms"] for s in subject_ids]
        a12s_ms = [subject_meta_metrics[s][m_key]["vargha_delaney_a12_ms"] for s in subject_ids]
        top10s_ms = [subject_meta_metrics[s][m_key]["top10_precision_ms"] for s in subject_ids]
        regrets_ms = [subject_meta_metrics[s][m_key]["regret_ms"] for s in subject_ids]
        fsrs_ms = [subject_meta_metrics[s][m_key]["fsr_ms"] for s in subject_ids]
        sats_ms = [subject_meta_metrics[s][m_key]["sat_ms"] for s in subject_ids]
        fars_ms = [subject_meta_metrics[s][m_key]["far_ms"] for s in subject_ids]

        rhos_fd = [subject_meta_metrics[s][m_key]["spearman_rho_fd"] for s in subject_ids]
        part_rhos_fd = [subject_meta_metrics[s][m_key]["partial_rho_fd"] for s in subject_ids]
        dcors_fd = [subject_meta_metrics[s][m_key]["dcor_fd"] for s in subject_ids]
        mis_fd = [subject_meta_metrics[s][m_key]["mi_fd"] for s in subject_ids]
        deltas_fd = [subject_meta_metrics[s][m_key]["delta_tau_fd"] for s in subject_ids]
        crs_fd = [subject_meta_metrics[s][m_key]["concordance_ratio_fd"] for s in subject_ids]
        a12s_fd = [subject_meta_metrics[s][m_key]["vargha_delaney_a12_fd"] for s in subject_ids]
        top10s_fd = [subject_meta_metrics[s][m_key]["top10_precision_fd"] for s in subject_ids]
        regrets_fd = [subject_meta_metrics[s][m_key]["regret_fd"] for s in subject_ids]
        fsrs_fd = [subject_meta_metrics[s][m_key]["fsr_fd"] for s in subject_ids]
        sats_fd = [subject_meta_metrics[s][m_key]["sat_fd"] for s in subject_ids]
        fars_fd = [subject_meta_metrics[s][m_key]["far_fd"] for s in subject_ids]

        cvs = [subject_meta_metrics[s][m_key]["cv"] for s in subject_ids]

        meta_ms = dersimonian_laird_meta_analysis(rhos_ms, sample_sizes)
        meta_part_ms = dersimonian_laird_meta_analysis(part_rhos_ms, sample_sizes)
        meta_fd = dersimonian_laird_meta_analysis(rhos_fd, sample_sizes)
        meta_part_fd = dersimonian_laird_meta_analysis(part_rhos_fd, sample_sizes)

        meta_synthesis[m_key] = {
            "name": m_key,
            "description": m_desc,
            "pooled_spearman_ms": meta_ms["pooled_rho"],
            "ci_95_ms": meta_ms["ci_95"],
            "pooled_partial_rho_ms": meta_part_ms["pooled_rho"],
            "ci_95_part_ms": meta_part_ms["ci_95"],
            "mean_kendall_tau_ms": float(np.mean(taus_ms)),
            "mean_pearson_r_ms": float(np.mean(pearsons_ms)),
            "mean_dcor_ms": float(np.mean(dcors_ms)),
            "mean_mutual_info_ms": float(np.mean(mis_ms)),
            "mean_delta_tau_ms": float(np.mean(deltas_ms)),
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
            "mean_delta_tau_fd": float(np.mean(deltas_fd)),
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

    # Print Formatted Comprehensive Table
    print("\n" + "-" * 165)
    print(f"| {'Metric':<14} | {'PartRho (MS)':>12} | {'dCor (MS)':>10} | {'MI (bits)':>10} | {'Delta-tau':>10} | {'CR %':>7} | {'A12':>6} | {'Top10 %':>8} | {'Regret':>7} | {'FSR %':>7} | {'Sat %':>6} | {'FAR %':>6} | {'I^2':>7} |")
    print("-" * 165)

    sorted_metrics = sorted(meta_synthesis.values(), key=lambda x: x["pooled_partial_rho_ms"], reverse=True)
    for m in sorted_metrics:
        print(f"| {m['name']:<14} | {m['pooled_partial_rho_ms']:>+12.4f} | {m['mean_dcor_ms']:>10.3f} | {m['mean_mutual_info_ms']:>10.3f} | {m['mean_delta_tau_ms']:>+10.4f} | {m['mean_concordance_ratio_ms']:>6.1%} | {m['mean_vargha_delaney_a12_ms']:>6.3f} | {m['mean_top10_precision_ms']:>7.1%} | {m['mean_regret_ms']:>7.3f} | {m['mean_fsr_ms']:>6.1%} | {m['mean_sat_ms']:>5.1%} | {m['mean_far_ms']:>5.1%} | {m['i_squared']:>6.1f}% |")
    print("-" * 165)

    # Save to JSON
    out_dir = LOCAL_ROOT / "experiments" / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "ultimate_meta_metrics_report.json"
    
    export_payload = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_subjects": len(subject_ids),
        "total_evaluated_suites": sum(sample_sizes),
        "meta_synthesis": meta_synthesis,
        "subject_meta_metrics": subject_meta_metrics
    }

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(export_payload, f, indent=2)

    print(f"\n[✓] Ultimate Meta-Metrics Pipeline Complete in {time.time() - t0:.2f}s!")
    print(f"[✓] Full report exported to: {out_file}\n")

if __name__ == "__main__":
    main()
