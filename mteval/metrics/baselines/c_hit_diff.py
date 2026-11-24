"""Hit-Count Weighted Metamorphic Coverage (mc_hit / C_hit_diff):."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import flatten_rows
from mteval.metrics.base import BaseAdequacyMetric, register_metric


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
