"""Among suites scoring >= threshold (saturated), fraction with fault score < 0.99."""

import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.meta_metrics._common import as_arrays


def saturation_rate(scores, faults, threshold: float = 0.99) -> float:
    """Among suites scoring >= threshold (saturated), fraction with fault score < 0.99.
    Lower is better. Same caveat as :func:`false_security_rate`."""
    s, f = as_arrays(scores, faults)
    sat = s >= threshold
    return float(np.mean(f[sat] < 0.99)) if sat.any() else 0.0


register(MetaMetric("saturation_rate", "diagnostic", lambda s, f, z: saturation_rate(s, f), False,
    description="Suites scoring >=0.99 that still miss faults"))
