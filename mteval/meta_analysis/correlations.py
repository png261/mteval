"""
Non-parametric correlation coefficients and Fisher transformations.
Includes native NumPy implementations with automatic SciPy acceleration.
"""

from typing import Tuple
import numpy as np

try:
    from scipy import stats
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

def _rankdata_numpy(a: np.ndarray) -> np.ndarray:
    """Compute average ranks for tied values using pure NumPy."""
    a = np.asarray(a)
    sorter = np.argsort(a)
    inv = np.empty(sorter.size, dtype=np.intp)
    inv[sorter] = np.arange(sorter.size)
    
    a_sorted = a[sorter]
    obs = np.r_[True, a_sorted[1:] != a_sorted[:-1]]
    dense = obs.cumsum()[inv]
    
    # Cumulative counts of each dense value
    count = np.r_[np.nonzero(obs)[0], len(a)]
    return 0.5 * (count[dense] + count[dense - 1] + 1)

def compute_spearman(x: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    """Compute Spearman rank correlation rho and approximate p-value."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 2 or np.all(x == x[0]) or np.all(y == y[0]):
        return 0.0, 1.0

    if HAS_SCIPY:
        res = stats.spearmanr(x, y)
        rho = float(res.statistic) if hasattr(res, 'statistic') else float(res[0])
        p_val = float(res.pvalue) if hasattr(res, 'pvalue') else float(res[1])
        return (0.0 if np.isnan(rho) else rho), (1.0 if np.isnan(p_val) else p_val)

    # Pure NumPy implementation
    rx = _rankdata_numpy(x)
    ry = _rankdata_numpy(y)
    cov = np.cov(rx, ry)
    std_x = np.std(rx, ddof=1)
    std_y = np.std(ry, ddof=1)
    if std_x == 0 or std_y == 0:
        return 0.0, 1.0
    rho = float(cov[0, 1] / (std_x * std_y))
    # No p-value without SciPy (previously a hard-coded 0.001)
    return float(np.clip(rho, -1.0, 1.0)), float("nan")

def compute_kendall(x: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    """Compute Kendall rank correlation tau-b."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 2:
        return 0.0, 1.0

    if HAS_SCIPY:
        res = stats.kendalltau(x, y)
        tau = float(res.statistic) if hasattr(res, 'statistic') else float(res[0])
        p_val = float(res.pvalue) if hasattr(res, 'pvalue') else float(res[1])
        return (0.0 if np.isnan(tau) else tau), (1.0 if np.isnan(p_val) else p_val)

    # Pure NumPy pairwise concordant/discordant calculation
    n = len(x)
    diff_x = x[:, None] - x[None, :]
    diff_y = y[:, None] - y[None, :]
    concordant = np.sum((diff_x > 0) & (diff_y > 0)) + np.sum((diff_x < 0) & (diff_y < 0))
    discordant = np.sum((diff_x > 0) & (diff_y < 0)) + np.sum((diff_x < 0) & (diff_y > 0))
    total_pairs = n * (n - 1)
    tau = float((concordant - discordant) / total_pairs) if total_pairs > 0 else 0.0
    # tau-a without tie correction and no p-value without SciPy (previously a hard-coded 0.001)
    return float(np.clip(tau, -1.0, 1.0)), float("nan")

def fisher_z_transform(r: float) -> float:
    """Transform correlation coefficient r to Fisher z scale."""
    clipped = np.clip(r, -0.999999, 0.999999)
    return float(0.5 * np.log((1.0 + clipped) / (1.0 - clipped)))

def inv_fisher_z(z: float) -> float:
    """Invert Fisher z scale back to correlation r."""
    exp2z = np.exp(2.0 * z)
    return float((exp2z - 1.0) / (exp2z + 1.0))
