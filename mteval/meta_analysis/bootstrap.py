"""
Paired Bootstrap Confidence Intervals and Holm-Bonferroni correction (SciPy / statsmodels).
"""

from typing import Tuple, List
import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests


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
    if diff.size == 0:
        return 0.0, 0.0, 0.0
    observed = float(np.mean(diff))
    if np.ptp(diff) == 0.0:  # constant differences: the bootstrap distribution is a point
        return observed, observed, observed
    res = stats.bootstrap((diff,), np.mean, n_resamples=n_resamples, confidence_level=ci,
                          method="percentile", random_state=np.random.default_rng(seed))
    return observed, float(res.confidence_interval.low), float(res.confidence_interval.high)


def holm_bonferroni_correction(p_values: List[float], alpha: float = 0.05) -> List[bool]:
    """
    Holm-Bonferroni step-down procedure (statsmodels.multipletests).
    Returns, for each hypothesis, whether it is rejected. NaN p-values are never rejected.
    """
    p = np.asarray(p_values, dtype=float)
    rejected = np.zeros(p.shape, dtype=bool)
    ok = np.isfinite(p)
    if ok.any():
        rejected[ok] = multipletests(p[ok], alpha=alpha, method="holm")[0]
    return [bool(v) for v in rejected]
