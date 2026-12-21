"""Spearman rank correlation and two-sided p-value. (0.0, 1.0) if degenerate."""

from typing import Tuple
import numpy as np
from scipy import stats
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import SPEARMAN
from mteval.meta_metrics._common import as_arrays, is_constant, nan0


def spearman_rho(x, y) -> Tuple[float, float]:
    """Spearman rank correlation and two-sided p-value. (0.0, 1.0) if degenerate."""
    x, y = as_arrays(x, y)
    if is_constant(x) or is_constant(y):
        return 0.0, 1.0
    res = stats.spearmanr(x, y)
    return nan0(res[0]), (1.0 if np.isnan(res[1]) else float(res[1]))


register(MetaMetric("spearman_rho", "association", lambda s, f, z: spearman_rho(s, f)[0], True,
    source=SPEARMAN, description="Spearman rank correlation"))
