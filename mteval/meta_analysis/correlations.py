"""
Rank correlation coefficients and Fisher z-transformation (SciPy / NumPy).
"""

from typing import Tuple

import numpy as np
from scipy import stats


def _finite(v: float, default: float) -> float:
    v = float(v)
    return default if np.isnan(v) else v


def compute_spearman(x: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    """Spearman rank correlation rho and two-sided p-value. (0.0, 1.0) if degenerate."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 2 or np.all(x == x[0]) or np.all(y == y[0]):
        return 0.0, 1.0
    res = stats.spearmanr(x, y)
    return _finite(res.statistic, 0.0), _finite(res.pvalue, 1.0)


def compute_kendall(x: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    """Kendall tau-b (tie-corrected) and two-sided p-value. (0.0, 1.0) if degenerate."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 2:
        return 0.0, 1.0
    res = stats.kendalltau(x, y)
    return _finite(res.statistic, 0.0), _finite(res.pvalue, 1.0)


def fisher_z_transform(r: float) -> float:
    """Transform correlation coefficient r to Fisher z scale (arctanh, r clipped away from +-1)."""
    return float(np.arctanh(np.clip(r, -0.999999, 0.999999)))


def inv_fisher_z(z: float) -> float:
    """Invert Fisher z scale back to correlation r (tanh; no overflow for large |z|)."""
    return float(np.tanh(z))
