"""
Sample New Adequacy Metric: Differential Entropy Coverage (C_diff_entropy).
Demonstrating how third-party researchers plug in a new method into MTEval.
"""

from typing import Dict, Any
import numpy as np
from mteval.metrics._arms import flatten_rows
from mteval.metrics.base import BaseAdequacyMetric, register_metric

@register_metric("C_diff_entropy", category="novel_hybrid")
class DifferentialEntropyMetric(BaseAdequacyMetric):
    """
    Novel Proposed Metric: Differential Entropy Coverage (C_diff_entropy).
    Weights differential branch coverage by execution frequency entropy to penalize
    trivial branch flipping while rewarding differential exploration of complex loop nests.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0:
            return 0.0

        selected = elements[suite_indices]
        if selected.ndim == 3 and selected.shape[1] >= 2:
            src_hits = selected[:, 0, :] > 0
            fol_hits = selected[:, 1, :] > 0
            diff_hits = np.bitwise_xor(src_hits, fol_hits)
            c_diff = float(np.mean(np.any(diff_hits, axis=0)))
            counts = np.sum(selected, axis=(0, 1))
        else:
            flat = flatten_rows(selected)
            mid = flat.shape[1] // 2
            if mid == 0:
                c_diff = float(np.mean(np.any(flat > 0, axis=0)))
            else:  # pair-split fallback (2 * N), consistent with C_diff
                c_diff = float(np.mean(np.any(np.bitwise_xor(flat[:, :mid] > 0, flat[:, mid:2 * mid] > 0), axis=0)))
            counts = np.sum(flat, axis=0)

        total = float(np.sum(counts))
        if total > 0 and len(counts) > 1:
            p = counts[counts > 0] / total
            entropy = float(-np.sum(p * np.log2(p)) / np.log2(len(counts)))
        else:
            entropy = 0.0

        # Weighted combination: base C_diff scaled by entropy distribution
        score = c_diff * (0.6 + 0.4 * entropy)
        return float(np.clip(score, 0.0, 1.0))
