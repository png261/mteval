"""Of the suites the metric ranks in its top ``k_ratio``, which fraction are also among the"""

import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.provenance import novel
from mteval.meta_metrics._common import EPS, as_arrays, is_constant


def top_k_precision(scores, faults, k_ratio: float = 0.10) -> float:
    """
    Of the suites the metric ranks in its top ``k_ratio``, which fraction are also among the
    top ``k_ratio`` by fault detection. Ties are handled in expectation (tied suites at the
    cut-off share the remaining slots) so the result does not depend on array order.
    """
    s, f = as_arrays(scores, faults)
    n = len(s)
    if n == 0:
        return 0.0
    if is_constant(f):
        return float("nan")  # every suite is "top": precision would be 1.0 for any metric, so it is undefined
    k = max(1, int(n * k_ratio))
    f_cut = np.sort(f)[::-1][k - 1]
    good = (f >= f_cut - EPS).astype(float)  # in the fault top-k (ties included)
    s_cut = np.sort(s)[::-1][k - 1]
    strict = s > s_cut + EPS
    tied = np.abs(s - s_cut) <= EPS
    slots = k - int(strict.sum())
    hits = good[strict].sum() + slots * (good[tied].mean() if tied.any() else 0.0)
    # chance level when good has more than k members is higher than k/n; keep raw hit rate
    return float(min(1.0, hits / k))


register(MetaMetric("top10_precision", "decision", lambda s, f, z: top_k_precision(s, f, 0.10), True,
    source=novel(), description="Overlap of metric top-10% and fault top-10%"))
