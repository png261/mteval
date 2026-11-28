"""Mean of differential coverage (C_diff) and pair coverage (C_pair)."""

from typing import Dict, Any
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel
from mteval.metrics.differential.c_diff import DifferentialCoverage
from mteval.metrics.differential.c_pair import PairCoverage


@register_metric("C_sub", category="metamorphic", source=novel())
class SubsumptionCoverage(BaseAdequacyMetric):
    """Mean of differential coverage (C_diff) and pair coverage (C_pair).

    (Despite the name no subsumption / path-basis analysis is performed.)"""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        c_diff = DifferentialCoverage().compute(suite_indices, telemetry)
        c_pair = PairCoverage().compute(suite_indices, telemetry)
        if np.isnan(c_diff) or np.isnan(c_pair):
            return float("nan")
        return float(0.5 * (c_diff + c_pair))
