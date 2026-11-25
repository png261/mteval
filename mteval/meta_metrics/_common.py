"""Shared helpers for the meta-metrics (input validation, degenerate-input guards)."""

from typing import List
import math
import numpy as np
from scipy import stats


EPS = 1e-9


# --------------------------------------------------------------------------- helpers
def as_arrays(*arrays) -> List[np.ndarray]:
    out = [np.asarray(a, dtype=float).ravel() for a in arrays]
    n = len(out[0])
    if any(len(a) != n for a in out):
        raise ValueError("all inputs must have the same length")
    if any(not np.all(np.isfinite(a)) for a in out):
        # NaN would silently become 0.0 / "best" in several meta-metrics; make the caller drop it.
        raise ValueError("inputs contain NaN or inf; drop non-finite suites before computing meta-metrics")
    return out


def is_constant(a: np.ndarray) -> bool:
    return len(a) < 2 or float(np.std(a)) < EPS


def nan0(v: float) -> float:
    return 0.0 if (v is None or np.isnan(v)) else float(v)


def a12(x: np.ndarray, y: np.ndarray) -> float:
    """Vargha-Delaney A12 = P(X > Y) + 0.5 P(X = Y) = U1 / (n_x n_y) (scipy Mann-Whitney U).
    Also the ROC AUC when x are the positives' scores and y the negatives'."""
    return float(stats.mannwhitneyu(x, y).statistic / (len(x) * len(y)))


# ---------------------------------------------------- 2. confounder (suite size) control
def partial_corr(r_xy: float, r_xz: float, r_yz: float) -> float:
    """Partial correlation r_xy.z = (r_xy - r_xz r_yz) / sqrt((1 - r_xz^2)(1 - r_yz^2)).
    Undefined (returned as 0.0) when z is (numerically) collinear with x or y."""
    if abs(r_xz) >= 1.0 - 1e-9 or abs(r_yz) >= 1.0 - 1e-9:
        return 0.0
    denom = math.sqrt((1.0 - r_xz ** 2) * (1.0 - r_yz ** 2))
    return float(np.clip((r_xy - r_xz * r_yz) / denom, -1.0, 1.0))


# ------------------------------------------- 3b. binary-outcome view (fault found / not found)
def detected_label(faults: np.ndarray) -> np.ndarray:
    """Boolean 'suite detected a fault' (fault > 0). As in Just et al. (FSE 2014), there is no
    fallback: when every suite has the same outcome the label is constant and callers return
    their neutral value (Just et al. exclude such faults). Note: on an aggregate fault score
    this means 'detected at least one fault'; Just et al. compute it per individual fault."""
    return faults > EPS


def need_sizes(sizes):
    if sizes is None:
        raise ValueError("this meta-metric needs `sizes`")
    return sizes
