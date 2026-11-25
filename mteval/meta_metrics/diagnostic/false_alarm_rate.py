"""Among suites scoring below the median, fraction that reach the maximum fault score."""

import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.provenance import novel
from mteval.meta_metrics._common import EPS, as_arrays


def false_alarm_rate(scores, faults) -> float:
    """Among suites scoring below the median, fraction that reach the maximum fault score.
    Lower is better. NaN when undefined."""
    s, f = as_arrays(scores, faults)
    if len(s) == 0 or f.max() <= EPS:
        return float("nan")  # no fault signal: undefined
    low = s < np.median(s)
    if not low.any():
        return float("nan")  # constant / tied scores: no below-median suites, undefined (not "perfect")
    return float(np.mean(np.isclose(f[low], f.max(), atol=1e-5)))


register(MetaMetric("false_alarm_rate", "diagnostic", lambda s, f, z: false_alarm_rate(s, f), False,
    source=novel(), description="Below-median-score suites that reach max faults"))
