"""
Classical and State-of-the-Art Baseline Adequacy Criteria for Metamorphic Testing.
Includes Follow-up Code Coverage Gain, Common Path Coverage, Hit-Count Differential (mc_hit),
and Random Sampling baseline.
"""

from typing import Dict, Any
import numpy as np
from mteval.metrics._arms import flatten_rows
from mteval.metrics.base import BaseAdequacyMetric, register_metric

@register_metric("followup_gain", category="baseline_metamorphic")
@register_metric("C_gain", category="baseline_metamorphic")
class FollowupGainMetric(BaseAdequacyMetric):
    """
    Follow-up Code Coverage Gain (followup_gain / C_gain):
    Measures the proportion of program entities visited by the follow-up execution t_fol
    that were NOT visited by the source execution t_src.
    Formula: |⋃ (Cov(t_fol) \\ Cov(t_src))| / N_entities
    """
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0

        selected = elements[suite_indices]
        if selected.ndim == 3 and selected.shape[1] >= 2:
            src_hits = selected[:, 0, :] > 0
            fol_hits = selected[:, 1, :] > 0
            # Follow-up gain: visited by follow-up arm AND NOT source arm
            gain_mask = np.bitwise_and(fol_hits, np.bitwise_not(src_hits))
            covered_gain = np.any(gain_mask, axis=0)
            return float(np.mean(covered_gain))
        else:
            flat = flatten_rows(selected)
            mid = flat.shape[1] // 2
            if mid == 0:
                return 0.0
            src_hits = flat[:, :mid] > 0
            fol_hits = flat[:, mid:2*mid] > 0
            gain_mask = np.bitwise_and(fol_hits, np.bitwise_not(src_hits))
            return float(np.mean(np.any(gain_mask, axis=0)))


@register_metric("cov_common", category="baseline_coverage")
@register_metric("C_common", category="baseline_coverage")
class CommonPathMetric(BaseAdequacyMetric):
    """
    Common Path Coverage (cov_common / C_common):
    Measures the proportion of program entities visited simultaneously by BOTH
    the source execution t_src and the follow-up execution t_fol.
    Formula: |⋃ (Cov(t_src) ∩ Cov(t_fol))| / N_entities
    """
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0

        selected = elements[suite_indices]
        if selected.ndim == 3 and selected.shape[1] >= 2:
            src_hits = selected[:, 0, :] > 0
            fol_hits = selected[:, 1, :] > 0
            # Common path: visited by both arms
            common_mask = np.bitwise_and(src_hits, fol_hits)
            covered_common = np.any(common_mask, axis=0)
            return float(np.mean(covered_common))
        else:
            flat = flatten_rows(selected)
            mid = flat.shape[1] // 2
            if mid == 0:
                return float(np.mean(np.any(flat > 0, axis=0)))
            common_mask = np.bitwise_and(flat[:, :mid] > 0, flat[:, mid:2*mid] > 0)
            return float(np.mean(np.any(common_mask, axis=0)))


@register_metric("mc_hit", category="baseline_metamorphic")
@register_metric("C_hit_diff", category="baseline_metamorphic")
class HitCountDifferentialMetric(BaseAdequacyMetric):
    """
    Hit-Count Weighted Metamorphic Coverage (mc_hit / C_hit_diff):
    Measures the proportion of program entities where execution frequencies differ
    between source and follow-up executions: hits(t_src, e) != hits(t_fol, e).
    """
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0

        selected = elements[suite_indices]
        if selected.ndim == 3 and selected.shape[1] >= 2:
            src_counts = selected[:, 0, :]
            fol_counts = selected[:, 1, :]
            # Frequency inequality mask
            freq_diff = src_counts != fol_counts
            covered_freq_diff = np.any(freq_diff, axis=0)
            return float(np.mean(covered_freq_diff))
        else:
            flat = flatten_rows(selected)
            mid = flat.shape[1] // 2
            if mid == 0:
                return float(np.mean(np.any(flat > 0, axis=0)))
            freq_diff = flat[:, :mid] != flat[:, mid:2*mid]
            return float(np.mean(np.any(freq_diff, axis=0)))


@register_metric("random_baseline", category="baseline_control")
@register_metric("C_random", category="baseline_control")
class RandomBaselineMetric(BaseAdequacyMetric):
    """
    Random Sampling Baseline (random_baseline / C_random):
    The suite size as a fraction of the pool (k / N). It carries no coverage information, so it
    is a pure suite-size proxy: used as a null baseline to expose size confounding.
    """
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0

        total_pool = len(elements)
        k = len(suite_indices)
        # Ratio of sampled tests to total pool, bounded in [0.0, 1.0]
        return float(np.clip(k / max(1, total_pool), 0.0, 1.0))
