"""Vargha-Delaney A12 between the fault scores of the upper half and the lower half of"""

import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import VARGHA_DELANEY
from mteval.meta_metrics._common import a12, as_arrays


def a12_median_split(scores, faults) -> float:
    """
    Vargha-Delaney A12 between the fault scores of the upper half and the lower half of
    suites ordered by metric score (median split). 0.5 = no effect, 1.0 = upper half always better.
    """
    s, f = as_arrays(scores, faults)
    med = np.median(s)
    hi, lo = f[s >= med], f[s < med]
    if len(hi) == 0 or len(lo) == 0:
        return 0.5
    return a12(hi, lo)


register(MetaMetric("a12_median_split", "decision", lambda s, f, z: a12_median_split(s, f), True,
    source=VARGHA_DELANEY, description="Vargha-Delaney A12, upper vs lower half by score"))
