"""
Paired Bootstrap Confidence Intervals and Holm-Bonferroni correction.
"""

from typing import Tuple, List
import numpy as np

def paired_bootstrap_ci(
    x: np.ndarray,
    y: np.ndarray,
    n_resamples: int = 2000,
    ci: float = 0.95,
    seed: int = 42
) -> Tuple[float, float, float]:
    """
    Compute Paired Bootstrap Confidence Interval for the difference in means (x - y).
    Returns (observed_diff, ci_lower, ci_upper).
    """
    rng = np.random.default_rng(seed)
    diff = x - y
    observed = float(np.mean(diff))
    n = len(diff)
    if n == 0:
        return 0.0, 0.0, 0.0

    boot_diffs = np.empty(n_resamples)
    for i in range(n_resamples):
        sample = rng.choice(diff, size=n, replace=True)
        boot_diffs[i] = np.mean(sample)

    alpha = (1.0 - ci) / 2.0
    low = float(np.percentile(boot_diffs, 100.0 * alpha))
    high = float(np.percentile(boot_diffs, 100.0 * (1.0 - alpha)))
    return observed, low, high

def holm_bonferroni_correction(p_values: List[float], alpha: float = 0.05) -> List[bool]:
    """
    Apply Holm-Bonferroni step-down procedure.
    Returns list of booleans indicating whether each hypothesis is rejected.
    """
    m = len(p_values)
    if m == 0:
        return []

    sorted_indices = np.argsort(p_values)
    rejected = [False] * m

    for rank, idx in enumerate(sorted_indices):
        p = p_values[idx]
        threshold = alpha / (m - rank)
        if p <= threshold:
            rejected[idx] = True
        else:
            break # Once one fails, all subsequent hypotheses are not rejected

    return rejected
