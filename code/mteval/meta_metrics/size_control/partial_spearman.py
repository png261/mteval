"""Spearman correlation of x and y after removing the rank-linear effect of z (size)."""

from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import PINGOUIN
from mteval.meta_metrics._common import as_arrays, is_constant, need_sizes, partial_corr
from mteval.meta_metrics.association.spearman_rho import spearman_rho


def partial_spearman(x, y, z) -> float:
    """Spearman correlation of x and y after removing the rank-linear effect of z (size)."""
    x, y, z = as_arrays(x, y, z)
    if is_constant(x) or is_constant(y):
        return 0.0
    if is_constant(z):  # nothing to control for
        return spearman_rho(x, y)[0]
    return partial_corr(spearman_rho(x, y)[0], spearman_rho(x, z)[0], spearman_rho(y, z)[0])


register(MetaMetric("partial_spearman", "size_control",
    lambda s, f, z: partial_spearman(s, f, need_sizes(z)), True, needs_sizes=True,
    source=PINGOUIN, description="Spearman controlling for suite size"))
