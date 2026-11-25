"""Kendall tau-b (tie-corrected) and two-sided p-value. (0.0, 1.0) if degenerate."""

from typing import Tuple
import numpy as np
from scipy import stats
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import KENDALL
from mteval.meta_metrics._common import as_arrays, is_constant, nan0


# ------------------------------------------------------ 1. association (score vs faults)
def kendall_tau(x, y) -> Tuple[float, float]:
    """Kendall tau-b (tie-corrected) and two-sided p-value. (0.0, 1.0) if degenerate."""
    x, y = as_arrays(x, y)
    if is_constant(x) or is_constant(y):
        return 0.0, 1.0
    res = stats.kendalltau(x, y)
    return nan0(res[0]), (1.0 if np.isnan(res[1]) else float(res[1]))


register(MetaMetric("kendall_tau", "association", lambda s, f, z: kendall_tau(s, f)[0], True,
    source=KENDALL, description="Kendall tau-b between score and fault detection"))
