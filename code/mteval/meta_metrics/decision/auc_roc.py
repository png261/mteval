"""AUC of using the metric score to recognise the *better* suites, where"""

import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import HANLEY_MCNEIL
from mteval.meta_metrics._common import a12, as_arrays, is_constant


def auc_roc(scores, faults) -> float:
    """
    AUC of using the metric score to recognise the *better* suites, where "better" means
    fault score above the median (falls back to >= median when that leaves one class).
    0.5 = random, 1.0 = perfect. Ties in score count half (rank-based, Mann-Whitney).
    """
    s, f = as_arrays(scores, faults)
    med = np.median(f)
    pos = f > med
    if pos.all() or not pos.any():
        pos = f >= med
    n_pos, n_neg = int(pos.sum()), int((~pos).sum())
    if n_pos == 0 or n_neg == 0 or is_constant(s):
        return 0.5
    return a12(s[pos], s[~pos])


register(MetaMetric("auc_roc", "decision", lambda s, f, z: auc_roc(s, f), True,
    source=HANLEY_MCNEIL, description="AUC of score for spotting above-median-fault suites"))
