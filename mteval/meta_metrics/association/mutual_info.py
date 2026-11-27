"""Histogram estimate of mutual information I(X;Y) in bits. Biased upward for small n"""

import numpy as np
from scipy import stats
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import COVER_THOMAS
from mteval.meta_metrics._common import as_arrays, is_constant


def mutual_information(x, y, bins: int = 10) -> float:
    """
    Histogram estimate of mutual information I(X;Y) in bits. Biased upward for small n
    (independent data still gives I > 0), so compare against a null baseline.
    """
    x, y = as_arrays(x, y)
    if is_constant(x) or is_constant(y):
        return 0.0
    c_xy, _, _ = np.histogram2d(x, y, bins=bins)
    p_xy = c_xy / c_xy.sum()
    # I(X;Y) = H(X) + H(Y) - H(X,Y)
    mi = (stats.entropy(p_xy.sum(axis=1), base=2) + stats.entropy(p_xy.sum(axis=0), base=2)
          - stats.entropy(p_xy.ravel(), base=2))
    return float(max(0.0, mi))


register(MetaMetric("mutual_info", "association", lambda s, f, z: mutual_information(s, f), True,
    source=COVER_THOMAS, description="Mutual information in bits (histogram estimate)"))
