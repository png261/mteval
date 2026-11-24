"""
Metamorphic-Specific Adequacy Criteria (Differential, Pair, Subsumption).
"""

from typing import Dict, Any
import numpy as np
from mteval.metrics._arms import flatten_rows
from mteval.metrics.base import BaseAdequacyMetric, register_metric

@register_metric("C_diff", category="metamorphic")
class DifferentialCoverage(BaseAdequacyMetric):
    """
    Differential Coverage (C_diff):
    Proportion of basic blocks or branches exhibiting differential traversal
    between source execution t_src and follow-up execution t_fol across the suite.
    Crucial for bypassing Common Path Blindness.
    """
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0

        selected = elements[suite_indices]
        if selected.ndim == 3 and selected.shape[1] >= 2:
            # selected has shape (N_selected, 2, N_blocks)
            src_hits = selected[:, 0, :] > 0
            fol_hits = selected[:, 1, :] > 0
            # Differential mask: block visited by one arm but NOT the other
            diff_hits = np.bitwise_xor(src_hits, fol_hits)
            # A block is differentially covered if ANY test pair in the suite triggers differential hit
            covered_diff = np.any(diff_hits, axis=0)
            return float(np.mean(covered_diff))
        else:
            # Pair-split fallback if stored sequentially (2 * N)
            flattened = flatten_rows(selected)
            # Compare first half vs second half
            mid = flattened.shape[1] // 2
            if mid == 0:
                return float(np.mean(np.any(flattened > 0, axis=0)))
            diff = np.bitwise_xor(flattened[:, :mid] > 0, flattened[:, mid:2*mid] > 0)
            return float(np.mean(np.any(diff, axis=0)))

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

@register_metric("C_sub", category="metamorphic")
class SubsumptionCoverage(BaseAdequacyMetric):
    """Mean of differential coverage (C_diff) and pair coverage (C_pair).

    (Despite the name no subsumption / path-basis analysis is performed.)"""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        c_diff = DifferentialCoverage().compute(suite_indices, telemetry)
        c_pair = PairCoverage().compute(suite_indices, telemetry)
        return float(0.5 * (c_diff + c_pair))
