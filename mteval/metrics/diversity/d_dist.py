"""Geometric Diversity (mean pairwise distance between test execution vectors)."""

from typing import Dict, Any
import numpy as np
from scipy.spatial.distance import pdist
from mteval.metrics._common import flatten_rows
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


@register_metric("D_dist", category="diversity", source=novel())
class DistanceDiversity(BaseAdequacyMetric):
    """Geometric Diversity (mean pairwise distance between test execution vectors)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        distances = telemetry.get("distances")
        if distances is not None:
            # Submatrix of distances among selected suite items
            sub_dist = distances[np.ix_(suite_indices, suite_indices)]
            n = len(suite_indices)
            if n <= 1:
                return 0.0
            # Exclude diagonal (distance to self = 0)
            off_diag = sub_dist[~np.eye(n, dtype=bool)]
            return float(np.mean(off_diag)) if len(off_diag) > 0 else 0.0

        # Fallback: compute directly from elements (pdist: O(n^2) memory, not O(n^2 * E))
        elements = telemetry.get("elements")
        if elements is None:
            return float("nan")
        if len(suite_indices) <= 1:
            return 0.0
        selected = flatten_rows(elements[suite_indices]).astype(float)
        pair_dist = pdist(selected)  # Euclidean distance between every pair of executions
        # Mean pairwise distance, normalized by the largest one (as before)
        return float(np.mean(pair_dist) / (np.max(pair_dist) + 1e-9))
