"""Rank-biserial correlation, 2*AUC - 1, between the score and"""

from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import WENDT72
from mteval.meta_metrics._common import a12, as_arrays, detected_label, is_constant


def rank_biserial(scores, faults) -> float:
    """
    Rank-biserial correlation, 2*AUC - 1, between the score and "suite detected a fault"
    (Mann-Whitney based, so robust to non-normal scores). In [-1, 1]; 0 = no relation.
    """
    s, f = as_arrays(scores, faults)
    lab = detected_label(f)
    n_pos, n_neg = int(lab.sum()), int((~lab).sum())
    if n_pos == 0 or n_neg == 0 or is_constant(s):
        return 0.0
    return float(2.0 * a12(s[lab], s[~lab]) - 1.0)


register(MetaMetric("rank_biserial", "binary_outcome", lambda s, f, z: rank_biserial(s, f), True,
    source=WENDT72, description="2*AUC-1 between score and 'detected a fault'"))
