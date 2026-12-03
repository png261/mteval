"""Harmonic Composite Adequacy: Balances Structural Coverage (C_diff) and Information Entropy (D_info)."""

from typing import Dict, Any
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel
from mteval.metrics.differential.c_diff import DifferentialCoverage
from mteval.metrics.diversity.d_info import InformationDiversity


@register_metric("A_comp", category="diversity", source=novel())
class CompositeAdequacy(BaseAdequacyMetric):
    """Harmonic Composite Adequacy: Balances Structural Coverage (C_diff) and Information Entropy (D_info)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        c_diff = DifferentialCoverage().compute(suite_indices, telemetry)
        d_info = InformationDiversity().compute(suite_indices, telemetry)
        if np.isnan(c_diff) or np.isnan(d_info):
            return float("nan")
        if (c_diff + d_info) == 0:
            return 0.0
        # Harmonic mean (F1-style)
        return float(2.0 * (c_diff * d_info) / (c_diff + d_info))
