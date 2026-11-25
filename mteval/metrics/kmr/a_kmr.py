"""Graded k-MR adequacy C^k_MT(C_c)."""

from typing import Any, Dict, Optional
import numpy as np
from mteval.metrics._common import GRANULARITY_KEYS
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import FU_AKMR
from mteval.metrics.kmr._kmr import kmr_requirement_scores


class KMRAdequacy(BaseAdequacyMetric):
    """Graded k-MR adequacy C^k_MT(C_c)."""
    k = 3
    granularity = "line"

    def __init__(self, k: Optional[int] = None, granularity: Optional[str] = None, **kwargs):
        super().__init__(**kwargs)
        if k is not None:
            self.k = int(k)
        if granularity is not None:
            self.granularity = granularity

    def _scores(self, suite_indices, telemetry):
        return kmr_requirement_scores(suite_indices, telemetry,
                                      GRANULARITY_KEYS[self.granularity], self.k)

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        s = self._scores(suite_indices, telemetry)
        return float("nan") if s is None or s.size == 0 else float(np.mean(s))


# Registered variants A_kMR{k}_{granularity}, k in 1..3, granularity in line/branch/func.
for _g in GRANULARITY_KEYS:
    for _k in (1, 2, 3):
        _name = f"A_kMR{_k}_{_g}"
        globals()[_name] = register_metric(_name, category="metamorphic_kmr", source=FU_AKMR)(
            type(_name, (KMRAdequacy,), {"k": _k, "granularity": _g, "__module__": __name__,
                                         "__doc__": f"k-MR adequacy C^k_MT, k={_k}, base={_g}"}))
