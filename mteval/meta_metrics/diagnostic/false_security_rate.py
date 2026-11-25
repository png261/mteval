"""Among suites scoring >= threshold, fraction that detect no fault. Lower is better."""

import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.provenance import novel
from mteval.meta_metrics._common import EPS, as_arrays


# -------------------------------------------------- 4. "false comfort" diagnostics
def false_security_rate(scores, faults, threshold: float = 0.8) -> float:
    """Among suites scoring >= threshold, fraction that detect no fault. Lower is better.
    NaN when no suite reaches the threshold (undefined, not a free 0.0)."""
    s, f = as_arrays(scores, faults)
    high = s >= threshold
    return float(np.mean(f[high] <= EPS)) if high.any() else float("nan")


register(MetaMetric("false_security_rate", "diagnostic", lambda s, f, z: false_security_rate(s, f), False,
    source=novel(), description="Suites scoring >=0.8 that catch nothing"))
