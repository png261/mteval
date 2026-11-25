"""Pearson linear correlation and its real two-sided p-value. (0.0, 1.0) if degenerate."""

from typing import Tuple
import numpy as np
from scipy import stats
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import PEARSON
from mteval.meta_metrics._common import as_arrays, is_constant, nan0


def pearson_r(x, y) -> Tuple[float, float]:
    """Pearson linear correlation and its real two-sided p-value. (0.0, 1.0) if degenerate."""
    x, y = as_arrays(x, y)
    if is_constant(x) or is_constant(y):
        return 0.0, 1.0
    res = stats.pearsonr(x, y)
    return nan0(res[0]), (1.0 if np.isnan(res[1]) else float(res[1]))


register(MetaMetric("pearson_r", "association", lambda s, f, z: pearson_r(s, f)[0], True,
    source=PEARSON, description="Pearson linear correlation"))
