"""Extra variance in fault detection explained by the metric *beyond suite size*:"""

import numpy as np
from scipy import stats
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import CHEN20_R2
from mteval.meta_metrics._common import as_arrays, is_constant, need_sizes


def incremental_r2(scores, faults, sizes) -> float:
    """
    Extra variance in fault detection explained by the metric *beyond suite size*:
    R2(rank(faults) ~ rank(size) + rank(score)) - R2(rank(faults) ~ rank(size)).
    This follows the regression option Chen et al. (ASE 2020, Sec. 5.1) suggest for measuring
    the "additional predictive power" of adequacy beyond size (their own main analysis, Sec. 6,
    compares against equal-size random baselines). Ranks are this project's choice, for
    robustness to non-linearity and ties.
    0 = the metric adds nothing once size is known; it cannot be negative.
    """
    s, f, z = as_arrays(scores, faults, sizes)
    if is_constant(s) or is_constant(f):
        return 0.0
    rf, rs = stats.rankdata(f), stats.rankdata(s)
    rz = stats.rankdata(z) if not is_constant(z) else np.zeros_like(z)

    import statsmodels.api as sm

    def r2(X):
        design = sm.add_constant(np.column_stack(X), has_constant="add")
        return float(sm.OLS(rf, design).fit().rsquared)

    base = r2([rz]) if not is_constant(z) else 0.0
    return float(max(0.0, r2([rz, rs]) - base)) if not is_constant(z) else float(max(0.0, r2([rs])))


register(MetaMetric("incremental_r2", "size_control",
    lambda s, f, z: incremental_r2(s, f, need_sizes(z)), True, needs_sizes=True,
    source=CHEN20_R2, description="Extra R2 of the metric over suite size alone (regression view)"))
