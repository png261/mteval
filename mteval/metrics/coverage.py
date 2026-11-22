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

@register_metric("C_branch", category="coverage")
class BranchCoverage(BaseAdequacyMetric):
    """Branch Coverage (proportion of conditional control-flow edges evaluated to true/false)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0
            
        selected = elements[suite_indices]
        if selected.ndim == 3 and selected.shape[1] >= 2:
            # First dimension: tests; Second dimension: branch conditions (true/false arms)
            branch_arm_true = selected[:, 0, :] > 0
            branch_arm_false = selected[:, 1, :] > 0
            covered_branches = np.any(branch_arm_true, axis=0).astype(int) + np.any(branch_arm_false, axis=0).astype(int)
            total_possible_branches = 2 * selected.shape[2]
            return float(np.sum(covered_branches) / total_possible_branches)
        else:
            # Standard 2D fallback: branch edges represented directly
            if selected.ndim > 2:
                selected = selected.reshape(len(suite_indices), -1)
            return float(np.mean(np.any(selected > 0, axis=0)))

@register_metric("C_func", category="coverage")
class FunctionCoverage(BaseAdequacyMetric):
    """Function Coverage (proportion of distinct functions invoked at least once)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        # Function coverage is derived from function entry elements
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0
        selected = elements[suite_indices]
        if selected.ndim > 2:
            selected = selected.reshape(len(suite_indices), -1)
        return float(np.mean(np.any(selected > 0, axis=0)))
