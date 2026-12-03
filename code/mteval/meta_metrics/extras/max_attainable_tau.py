"""Largest Kendall tau-b ANY untied score vector could reach against these fault values:"""

import numpy as np
from scipy import stats
from mteval.meta_metrics._common import as_arrays, is_constant


# ---------------------------------------------------- 3c. data-quality / bounds diagnostics
def max_attainable_tau(faults) -> float:
    """
    Largest Kendall tau-b ANY untied score vector could reach against these fault values:
    sqrt((n0 - n2) / n0) with n0 = n(n-1)/2 pairs and n2 = pairs tied in ``faults``.
    When fault scores take few distinct values, every correlation is capped below 1 (compare the bound Chen et al.
    2020 derive for the point-biserial correlation; this tau-b cap is the project's own analogue, not from the paper), so compare metrics within a subject and read tau relative to this cap.
    """
    (f,) = as_arrays(faults)
    n = len(f)
    if n < 2:
        return 0.0
    f = np.round(f, 12)
    if is_constant(f):
        return 0.0
    # tau-b of the best possible untied score: one that orders suites exactly as f does
    return float(stats.kendalltau(stats.rankdata(f, method="ordinal"), f).statistic)
