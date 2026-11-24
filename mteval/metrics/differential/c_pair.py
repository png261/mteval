"""Pairwise Execution Coverage (proportion of elements covered simultaneously by both arms)."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import flatten_rows
from mteval.metrics.base import BaseAdequacyMetric, register_metric


@register_metric("C_pair", category="metamorphic")
class PairCoverage(BaseAdequacyMetric):
    """Pairwise Execution Coverage (proportion of elements covered simultaneously by both arms)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0
            
        selected = elements[suite_indices]
        if selected.ndim == 3 and selected.shape[1] >= 2:
            both_hits = (selected[:, 0, :] > 0) & (selected[:, 1, :] > 0)
            return float(np.mean(np.any(both_hits, axis=0)))
        else:
            # Pair-split fallback if stored sequentially (2 * N), consistent with C_diff
            flattened = flatten_rows(selected)
            mid = flattened.shape[1] // 2
            if mid == 0:
                return float(np.mean(np.any(flattened > 0, axis=0)))
            both = (flattened[:, :mid] > 0) & (flattened[:, mid:2 * mid] > 0)
            return float(np.mean(np.any(both, axis=0)))
