"""Among suites scoring >= threshold (saturated), fraction with fault score < 0.99."""

import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.provenance import novel
from mteval.meta_metrics._common import as_arrays


def saturation_rate(scores, faults, threshold: float = 0.99) -> float:
    """Among suites scoring >= threshold (saturated), fraction with fault score < 0.99.
    Lower is better. NaN when no suite is saturated (undefined, not a free 0.0)."""
    s, f = as_arrays(scores, faults)
    sat = s >= threshold
    return float(np.mean(f[sat] < 0.99)) if sat.any() else float("nan")


register(MetaMetric("saturation_rate", "diagnostic", lambda s, f, z: saturation_rate(s, f), False,
    source=novel(), description="Suites scoring >=0.99 that still miss faults"))
