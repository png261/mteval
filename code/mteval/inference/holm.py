"""Holm-Bonferroni step-down correction (statsmodels)."""

from typing import List

import numpy as np
from statsmodels.stats.multitest import multipletests


def holm_adjusted_pvalues(p_values) -> List[float]:
    """Holm-Bonferroni *adjusted* p-values (step-down, monotone). Same order as input.
    NaN p-values stay NaN and do not count as tests."""
    p = np.asarray(p_values, dtype=float)
    adjusted = np.full(p.shape, np.nan)
    ok = np.isfinite(p)
    if ok.any():
        adjusted[ok] = multipletests(p[ok], method="holm")[1]
    return [float(v) for v in adjusted]


def holm_bonferroni_correction(p_values: List[float], alpha: float = 0.05) -> List[bool]:
    """
    Holm-Bonferroni step-down procedure.
    Returns, for each hypothesis, whether it is rejected. NaN p-values are never rejected.
    """
    adjusted = np.asarray(holm_adjusted_pvalues(p_values), dtype=float)
    return [bool(v <= alpha) for v in adjusted]  # NaN <= alpha is False
