"""Suite-size baseline (C_size): the suite size as a fraction of the pool, k / N."""

from typing import Any, Dict

import numpy as np

from mteval.metrics._common import pool_size
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


@register_metric("C_size", category="baseline_control",
                 source=novel("size proxy: exposes size confounding when suites of different sizes are compared"))
class SuiteSizeMetric(BaseAdequacyMetric):
    """Suite-size baseline (C_size): k / N, the suite size as a fraction of the pool.

    It carries no coverage information, so any correlation it shows with the ground truth is due to
    suite size alone. It is constant (and its tau undefined) when all suites have the same size.
    (Before this change the name C_random computed this quantity.)
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        total_pool = pool_size(telemetry)
        if total_pool == 0:
            return float("nan")
        return float(np.clip(len(suite_indices) / total_pool, 0.0, 1.0))
