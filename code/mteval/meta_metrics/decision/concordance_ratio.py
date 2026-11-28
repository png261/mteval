"""P(fault(A) > fault(B)) + 0.5 * P(fault(A) = fault(B)), over ordered suite pairs with"""

import numpy as np
from scipy import stats
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import SOMERS
from mteval.meta_metrics._common import as_arrays, is_constant


# ------------------------------------------------------------ 3. decision / selection
def concordance_ratio(scores, faults) -> float:
    """
    P(fault(A) > fault(B)) + 0.5 * P(fault(A) = fault(B)), over ordered suite pairs with
    score(A) > score(B). Ties in fault detection count half, so an uninformative metric
    gets 0.5 even when fault scores are heavily tied; 1.0 means a higher score always means
    strictly more fault detection. Returns 0.5 if the metric never separates two suites.
    Equals (1 + Somers' D(faults | scores)) / 2, computed with scipy.stats.somersd.
    """
    s, f = as_arrays(scores, faults)
    if is_constant(s) or is_constant(f):
        return 0.5
    # Somers' D(f | s) = (C - D) / (n0 - T_s) = tau_b * sqrt((n0 - T_f) / (n0 - T_s)). Computed from
    # tau_b because scipy.stats.somersd builds a contingency table that takes seconds at n ~ 200.
    n = len(s)
    n0 = n * (n - 1) / 2.0
    ties = lambda a: float(sum(c * (c - 1) / 2.0 for c in np.unique(a, return_counts=True)[1]))
    tau_b = stats.kendalltau(s, f).statistic
    somers_d = tau_b * float(np.sqrt((n0 - ties(f)) / (n0 - ties(s))))
    return float((1.0 + np.clip(somers_d, -1.0, 1.0)) / 2.0)


register(MetaMetric("concordance_ratio", "decision", lambda s, f, z: concordance_ratio(s, f), True,
    source=SOMERS, description="P(better score -> not worse faults)"))
