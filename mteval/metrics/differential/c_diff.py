"""Differential Coverage (C_diff): fraction of program elements visited by exactly one arm (source XOR follow-up) in at least one pair of the suite. Bypasses Common Path Blindness. NaN when paired data is missing."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import paired_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import BA_C_DIFF


@register_metric("C_diff", category="metamorphic", source=BA_C_DIFF)
class DifferentialCoverage(BaseAdequacyMetric):
    """Differential Coverage (C_diff): fraction of program elements visited by exactly one arm (source XOR follow-up) in at least one pair of the suite. Bypasses Common Path Blindness. NaN when paired data is missing."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = paired_arms(telemetry, suite_indices)
        if arms is None:
            return float("nan")
        src, fol = arms
        return float(np.mean(np.any((src > 0) ^ (fol > 0), axis=0)))
