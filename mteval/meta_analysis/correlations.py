"""
Fisher z-transformation, plus the rank correlations under their historical names.

The correlation implementations live in :mod:`mteval.meta_analysis.meta_metrics`
(``compute_spearman`` = ``spearman_rho``, ``compute_kendall`` = ``kendall_tau``), so there is a
single copy of each.
"""

import numpy as np

from mteval.meta_analysis.meta_metrics import kendall_tau as compute_kendall  # noqa: F401
from mteval.meta_analysis.meta_metrics import spearman_rho as compute_spearman  # noqa: F401


def fisher_z_transform(r: float) -> float:
    """Transform correlation coefficient r to Fisher z scale (arctanh, r clipped away from +-1)."""
    return float(np.arctanh(np.clip(r, -0.999999, 0.999999)))


def inv_fisher_z(z: float) -> float:
    """Invert Fisher z scale back to correlation r (tanh; no overflow for large |z|)."""
    return float(np.tanh(z))
