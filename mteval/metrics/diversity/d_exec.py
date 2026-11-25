"""Execution Profile Diversity (variance of frequency hit counts across tests)."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import flatten_rows
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


@register_metric("D_exec", category="diversity", source=novel())
class ExecutionDiversity(BaseAdequacyMetric):
    """Execution Profile Diversity (variance of frequency hit counts across tests)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return float("nan")
        if len(suite_indices) <= 1:
            return 0.0
            
        selected = elements[suite_indices]
        if selected.ndim > 2:
            selected = flatten_rows(selected)
            
        # Log2 hit-count transformation to dampen high-frequency loops
        log_counts = np.log2(selected.astype(float) + 1.0)
        # Compute mean standard deviation across all blocks
        std_devs = np.std(log_counts, axis=0)
        return float(np.mean(std_devs) / (np.max(std_devs) + 1e-9))
