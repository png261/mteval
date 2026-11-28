"""Kendall partial correlation (Kendall 1942) of x and y given z (size)."""

from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import KENDALL_PARTIAL
from mteval.meta_metrics._common import as_arrays, is_constant, need_sizes, partial_corr
from mteval.meta_metrics.association.kendall_tau import kendall_tau


def partial_kendall(x, y, z) -> float:
    """Kendall partial correlation (Kendall 1942) of x and y given z (size)."""
    x, y, z = as_arrays(x, y, z)
    if is_constant(x) or is_constant(y):
        return 0.0
    if is_constant(z):
        return kendall_tau(x, y)[0]
    return partial_corr(kendall_tau(x, y)[0], kendall_tau(x, z)[0], kendall_tau(y, z)[0])


register(MetaMetric("partial_kendall", "size_control",
    lambda s, f, z: partial_kendall(s, f, need_sizes(z)), True, needs_sizes=True,
    source=KENDALL_PARTIAL, description="Kendall partial correlation controlling for suite size"))
