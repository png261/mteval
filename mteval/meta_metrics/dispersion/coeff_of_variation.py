"""CV = sigma/mu of the metric scores, with the *sample* standard deviation (ddof=1), which"""

import numpy as np
from scipy import stats
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import BA_CV
from mteval.meta_metrics._common import EPS, as_arrays


def coefficient_of_variation(scores) -> float:
    """
    CV = sigma/mu of the metric scores, with the *sample* standard deviation (ddof=1), which
    is what reproduces Table 5 of Ba, Jiang & Rigger, "Metamorphic Coverage" (they use it as
    a sensitivity measure). Pure dispersion: ignores faults entirely. 0.0 if n < 2 or mu ~ 0.
    """
    (s,) = as_arrays(scores)
    if len(s) < 2 or abs(float(np.mean(s))) <= EPS:
        return 0.0
    return float(stats.variation(s, ddof=1))


register(MetaMetric("coeff_of_variation", "dispersion", lambda s, f, z: coefficient_of_variation(s), True,
    uses_faults=False, source=BA_CV, description="sigma/mu of the scores (ignores faults)"))
