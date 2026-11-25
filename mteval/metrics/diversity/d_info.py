"""Information-Theoretic Diversity (Shannon Entropy of execution frequency distribution)."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import flatten_rows
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


@register_metric("D_info", category="diversity", source=novel())
class InformationDiversity(BaseAdequacyMetric):
    """Information-Theoretic Diversity (Shannon Entropy of execution frequency distribution)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return float("nan")
        if len(suite_indices) == 0:
            return 0.0
            
        selected = elements[suite_indices]
        if selected.ndim > 2:
            selected = flatten_rows(selected)
            
        total_counts = np.sum(selected, axis=0).astype(float)
        total_sum = np.sum(total_counts)
        if total_sum == 0:
            return 0.0
            
        # Probability distribution over executed blocks
        probs = total_counts[total_counts > 0] / total_sum
        entropy = -np.sum(probs * np.log2(probs))
        max_entropy = np.log2(len(total_counts)) if len(total_counts) > 1 else 1.0
        return float(entropy / max_entropy)
