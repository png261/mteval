"""Distance correlation (Szekely et al. 2007), in [0, 1]; detects non-linear dependence."""

import math
import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import SZEKELY
from mteval.meta_metrics._common import as_arrays, is_constant


def distance_correlation(x, y) -> float:
    """
    Distance correlation (Szekely et al. 2007), in [0, 1]; detects non-linear dependence.
    This is the plain (biased) V-statistic, so it is > 0 even for independent data when
    n is small. Compare against a null baseline before reading its absolute value.
    """
    x, y = as_arrays(x, y)
    n = len(x)
    if n < 4 or is_constant(x) or is_constant(y):
        return 0.0
    a = np.abs(x[:, None] - x[None, :])
    b = np.abs(y[:, None] - y[None, :])
    A = a - a.mean(axis=0)[None, :] - a.mean(axis=1)[:, None] + a.mean()
    B = b - b.mean(axis=0)[None, :] - b.mean(axis=1)[:, None] + b.mean()
    dcov2 = float(np.sum(A * B)) / (n * n)
    dvx = float(np.sum(A * A)) / (n * n)
    dvy = float(np.sum(B * B)) / (n * n)
    if dcov2 <= 0 or dvx * dvy <= 1e-24:
        return 0.0
    return float(np.clip(math.sqrt(dcov2 / math.sqrt(dvx * dvy)), 0.0, 1.0))


register(MetaMetric("distance_corr", "association", lambda s, f, z: distance_correlation(s, f), True,
    source=SZEKELY, description="Distance correlation (non-linear dependence)"))
