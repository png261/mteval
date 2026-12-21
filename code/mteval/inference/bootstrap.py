"""
Paired bootstrap confidence intervals (scipy.stats.bootstrap).
"""

from typing import Tuple
import numpy as np
from scipy import stats


def paired_bootstrap_ci(
    x: np.ndarray,
    y: np.ndarray,
    n_resamples: int = 2000,
    ci: float = 0.95,
    seed: int = 42
) -> Tuple[float, float, float]:
    """
    Paired percentile-bootstrap confidence interval for the mean difference (x - y)
    (scipy.stats.bootstrap). Returns (observed_diff, ci_lower, ci_upper).
    """
    diff = np.asarray(x, dtype=float) - np.asarray(y, dtype=float)
    if diff.size == 0 or not np.all(np.isfinite(diff)):
        return float("nan"), float("nan"), float("nan")
    observed = float(np.mean(diff))
    if np.ptp(diff) == 0.0:  # constant differences: the bootstrap distribution is a point
        return observed, observed, observed
    res = stats.bootstrap((diff,), np.mean, n_resamples=n_resamples, confidence_level=ci,
                          method="percentile", random_state=np.random.default_rng(seed))
    return observed, float(res.confidence_interval.low), float(res.confidence_interval.high)

