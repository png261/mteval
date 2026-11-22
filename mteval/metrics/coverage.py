"""
Structural Code Coverage criteria (Statement, Branch, Function).
"""

from typing import Dict, Any
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric

@register_metric("C_stmt", category="coverage")
class StatementCoverage(BaseAdequacyMetric):
    """Statement Coverage (proportion of executable lines covered by any test in the suite)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0
        
        # Shape: (N_tests, ...) or (N_tests, N_elements)
        # Select rows corresponding to the suite
        selected = elements[suite_indices]
        if selected.ndim == 3:
            # Code block is covered if EITHER test arm executes it
            covered_mask = np.any(selected > 0, axis=(0, 1))
            return float(np.mean(covered_mask))
        elif selected.ndim > 2:
            selected = selected.reshape(len(suite_indices), -1)
            
        covered_mask = np.any(selected > 0, axis=0)
        return float(np.mean(covered_mask))

def _union_coverage(selected: np.ndarray) -> float:
    """Fraction of elements covered by either side of any pair of the suite."""
    if selected.ndim == 3:  # (pairs, sides, elements)
        return float(np.mean(np.any(selected > 0, axis=(0, 1))))
    return float(np.mean(np.any(selected > 0, axis=0)))


@register_metric("C_branch", category="coverage")
class BranchCoverage(BaseAdequacyMetric):
    """Branch Coverage: fraction of branch outcomes taken by either side of any pair (union over the suite).

    Needs per-pair branch data (``<pid>_<side>_branch`` in elements.npz, exposed as telemetry["elements_branch"]).
    Without it the result is NaN. The previous version treated the source/follow-up sides as the true/false arms of
    a branch, which is the average line coverage of the two sides, not branch coverage.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements_branch")
        if elements is None or len(elements) == 0:
            return float("nan")
        return _union_coverage(elements[suite_indices])


@register_metric("C_func", category="coverage")
class FunctionCoverage(BaseAdequacyMetric):
    """Function Coverage: fraction of functions entered by either side of any pair (union over the suite).

    Needs per-pair function data (telemetry["elements_func"]); NaN without it (the previous version returned line
    coverage under this name).
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements_func")
        if elements is None or len(elements) == 0:
            return float("nan")
        return _union_coverage(elements[suite_indices])
