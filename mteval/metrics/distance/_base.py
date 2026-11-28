from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric
from mteval.metrics.distance._distances import pool_pair_distances


class EDBase(BaseAdequacyMetric):
    kind = "jaccard"
    key = "lines"
    agg = "mean"

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        d = pool_pair_distances(telemetry, self.kind, self.key)
        if d is None:
            return float("nan")
        sel = d[np.asarray(suite_indices, dtype=np.intp)]
        if sel.size == 0:
            return 0.0
        return float(np.max(sel) if self.agg == "max" else np.mean(sel))
