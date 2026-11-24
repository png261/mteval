"""Random Sampling Baseline (random_baseline / C_random):."""

from typing import Dict, Any
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric


@register_metric("random_baseline", category="baseline_control")
@register_metric("C_random", category="baseline_control")
class RandomBaselineMetric(BaseAdequacyMetric):
    """
    Random Sampling Baseline (random_baseline / C_random):
    The suite size as a fraction of the pool (k / N). It carries no coverage information, so it
    is a pure suite-size proxy: used as a null baseline to expose size confounding.
    """
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0

        total_pool = len(elements)
        k = len(suite_indices)
        # Ratio of sampled tests to total pool, bounded in [0.0, 1.0]
        return float(np.clip(k / max(1, total_pool), 0.0, 1.0))
