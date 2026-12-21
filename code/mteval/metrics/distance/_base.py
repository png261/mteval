from typing import Any, Dict, Optional
import numpy as np
from mteval.metrics._common import _warn_once, raw_array
from mteval.metrics.base import BaseAdequacyMetric
from mteval.metrics.distance._distances import pool_pair_distances


class EDBase(BaseAdequacyMetric):
    kind = "jaccard"
    key = "lines"
    agg = "mean"
    # Telemetry key with raw execution counts, preferred over `key` when present (Cao's frequency distances).
    # Without it the metric falls back to `key` and warns when the loader marked those values as coarse.
    count_key: Optional[str] = None

    def _data_key(self, telemetry: Dict[str, Any]) -> str:
        if self.count_key is None:
            return self.key
        if raw_array(telemetry, self.count_key) is not None:
            return self.count_key
        res = (telemetry.get("count_resolution") or {}).get(self.key)
        if res in ("log2", "binary"):
            _warn_once(f"telemetry has no '{self.count_key}'; {type(self).__name__} uses '{self.key}', whose values "
                       f"are {'floor(log2) buckets' if res == 'log2' else '0/1'}, not raw counts"
                       + ("; branch frequency distances then equal BCMD" if res == "binary" else ""))
        return self.key

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        d = pool_pair_distances(telemetry, self.kind, self._data_key(telemetry))
        if d is None:
            return float("nan")
        sel = d[np.asarray(suite_indices, dtype=np.intp)]
        if sel.size == 0:
            return 0.0
        return float(np.max(sel) if self.agg == "max" else np.mean(sel))
