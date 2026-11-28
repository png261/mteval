"""Fraction of requirements for which the k-MR condition holds (K_r = 1)."""

from typing import Any, Dict
import numpy as np
from mteval.metrics._common import GRANULARITY_KEYS
from mteval.metrics.base import register_metric
from mteval.references import FU_CKMR
from mteval.metrics.kmr.a_kmr import KMRAdequacy


class KMRCoverage(KMRAdequacy):
    """Fraction of requirements for which the k-MR condition holds (K_r = 1).

    Project extension: the paper's criterion (Def. 4) is all-or-nothing, i.e. it holds
    exactly when this value (or A_kMR) equals 1.0."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        s = self._scores(suite_indices, telemetry)
        return float("nan") if s is None or s.size == 0 else float(np.mean(s >= 1.0))


# Registered variants C_kMR{k}_{granularity}.
for _g in GRANULARITY_KEYS:
    for _k in (1, 2, 3):
        _name = f"C_kMR{_k}_{_g}"
        globals()[_name] = register_metric(_name, category="metamorphic_kmr", source=FU_CKMR)(
            type(_name, (KMRCoverage,), {"k": _k, "granularity": _g, "__module__": __name__,
                                         "__doc__": f"k-MR criterion satisfaction, k={_k}, base={_g}"}))
