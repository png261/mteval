"""Among suites scoring >= threshold, fraction that detect no fault. Lower is better."""

import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.meta_metrics._common import EPS, as_arrays


# -------------------------------------------------- 4. "false comfort" diagnostics
def false_security_rate(scores, faults, threshold: float = 0.8) -> float:
    """Among suites scoring >= threshold, fraction that detect no fault. Lower is better.
    Note: a metric whose scores never reach the threshold gets 0.0 for free."""
    s, f = as_arrays(scores, faults)
    high = s >= threshold
    return float(np.mean(f[high] <= EPS)) if high.any() else 0.0


register(MetaMetric("false_security_rate", "diagnostic", lambda s, f, z: false_security_rate(s, f), False,
    description="Suites scoring >=0.8 that catch nothing"))
