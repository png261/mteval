"""Common Path Coverage (cov_common / C_common):."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import flatten_rows
from mteval.metrics.base import BaseAdequacyMetric, register_metric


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
