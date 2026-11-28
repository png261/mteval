"""Pairwise Execution Coverage (C_pair): fraction of elements covered by BOTH arms of at least one pair. NaN when paired data is missing."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import paired_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


@register_metric("C_pair", category="metamorphic", source=novel())
class PairCoverage(BaseAdequacyMetric):
    """Pairwise Execution Coverage (C_pair): fraction of elements covered by BOTH arms of at least one pair. NaN when paired data is missing."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = paired_arms(telemetry, suite_indices)
        if arms is None:
            return float("nan")
        src, fol = arms
        return float(np.mean(np.any((src > 0) & (fol > 0), axis=0)))
