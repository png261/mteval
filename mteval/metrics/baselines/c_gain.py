"""Follow-up Code Coverage Gain (followup_gain / C_gain):."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import flatten_rows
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
