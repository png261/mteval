"""P(fault(A) > fault(B)) + 0.5 * P(fault(A) = fault(B)), over ordered suite pairs with"""

from scipy import stats
from mteval.meta_metrics.base import MetaMetric, register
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
    return float((1.0 + stats.somersd(s, f).statistic) / 2.0)


register(MetaMetric("concordance_ratio", "decision", lambda s, f, z: concordance_ratio(s, f), True,
    description="P(better score -> not worse faults)"))
