"""McFadden pseudo-R2 gain from adding the (standardised) score to a logistic model of"""

import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import MCFADDEN
from mteval.meta_metrics._common import EPS, as_arrays, detected_label, is_constant, need_sizes


def logistic_gain(scores, faults, sizes) -> float:
    """
    McFadden pseudo-R2 gain from adding the (standardised) score to a logistic model of
    "suite detected a fault" that already contains suite size. This is the logistic-regression
    analogue of :func:`incremental_r2` for binary outcomes. 0 = adds nothing.
    """
    import warnings
    import statsmodels.api as sm
    from statsmodels.tools.sm_exceptions import PerfectSeparationError

    s, f, z = as_arrays(scores, faults, sizes)
    y = detected_label(f).astype(float)
    if is_constant(s) or y.min() == y.max():
        return 0.0

    def llf(cols) -> float:
        """Log-likelihood of a statsmodels Logit fit; 0.0 (perfect fit) only under complete separation,
        NaN for any other failure (e.g. singular design when the score is collinear with size)."""
        X = sm.add_constant(np.column_stack(cols), has_constant="add") if cols else np.ones((len(y), 1))
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                return float(sm.Logit(y, X).fit(disp=0, maxiter=200).llf)
        except PerfectSeparationError:
            return 0.0
        except Exception:  # singular matrix etc.: the fit is undefined, not perfect
            return float("nan")

    size_cols = [] if is_constant(z) else [z]
    null, base, full = llf([]), llf(size_cols), llf(size_cols + [s])
    if np.isnan(null) or np.isnan(base) or np.isnan(full):
        return float("nan")
    if -null <= EPS:
        return 0.0
    # McFadden pseudo-R2 gain: (LL_full - LL_base) / -LL_null
    return float(max(0.0, (full - base) / -null))


register(MetaMetric("logistic_gain", "size_control",
    lambda s, f, z: logistic_gain(s, f, need_sizes(z)), True, needs_sizes=True,
    source=MCFADDEN, description="McFadden R2 gain of the score over size, for 'detected a fault'"))
