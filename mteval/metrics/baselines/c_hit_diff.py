"""Hit-Count Differential Metamorphic Coverage (mc_hit / C_hit_diff): fraction of elements whose hit count differs between the arms in at least one pair. NaN when paired data is missing."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import paired_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import BA_HIT_DIFF


@register_metric("mc_hit", category="baseline_metamorphic", source=BA_HIT_DIFF)
@register_metric("C_hit_diff", category="baseline_metamorphic", source=BA_HIT_DIFF)
class HitCountDifferentialMetric(BaseAdequacyMetric):
    """Hit-Count Differential Metamorphic Coverage (mc_hit / C_hit_diff): fraction of elements whose hit count differs between the arms in at least one pair. NaN when paired data is missing."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = paired_arms(telemetry, suite_indices)
        if arms is None:
            return float("nan")
        src, fol = arms
        return float(np.mean(np.any(src != fol, axis=0)))
