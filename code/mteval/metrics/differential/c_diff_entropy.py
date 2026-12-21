"""Novel Proposed Metric: Differential Entropy Coverage (C_diff_entropy)."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import paired_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


@register_metric("C_diff_entropy", category="novel_hybrid", source=novel())
class DifferentialEntropyMetric(BaseAdequacyMetric):
    """
    Novel Proposed Metric: Differential Entropy Coverage (C_diff_entropy).
    C_diff scaled by (0.6 + 0.4 * H / log2(E)), H = Shannon entropy of the suite's execution
    frequencies over the E elements. NaN when paired data is missing.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = paired_arms(telemetry, suite_indices)
        if arms is None:
            return float("nan")
        src, fol = arms
        c_diff = float(np.mean(np.any((src > 0) ^ (fol > 0), axis=0)))
        counts = src.sum(axis=0, dtype=np.float64) + fol.sum(axis=0, dtype=np.float64)
        total = float(counts.sum())
        if total > 0 and len(counts) > 1:
            p = counts[counts > 0] / total
            entropy = float(-np.sum(p * np.log2(p)) / np.log2(len(counts)))
        else:
            entropy = 0.0
        return float(np.clip(c_diff * (0.6 + 0.4 * entropy), 0.0, 1.0))
