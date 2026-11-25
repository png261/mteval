"""Random Sampling Baseline (random_baseline / C_random):."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import pool_size
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


@register_metric("random_baseline", category="baseline_control", source=novel())
@register_metric("C_random", category="baseline_control", source=novel())
class RandomBaselineMetric(BaseAdequacyMetric):
    """
    Random Sampling Baseline (random_baseline / C_random):
    The suite size as a fraction of the pool (k / N). It carries no coverage information, so it
    is a pure suite-size proxy: used as a null baseline to expose size confounding.
    """
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        total_pool = pool_size(telemetry)
        if total_pool == 0:
            return float("nan")
        k = len(suite_indices)
        # Ratio of sampled tests to total pool, bounded in [0.0, 1.0]
        return float(np.clip(k / max(1, total_pool), 0.0, 1.0))
