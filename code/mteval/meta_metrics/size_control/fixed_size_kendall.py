"""Kendall tau per suite size, as reported by Inozemtseva & Holmes (ICSE 2014): one"""

from typing import Dict
import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import IH14
from mteval.meta_metrics._common import as_arrays, is_constant, need_sizes
from mteval.meta_metrics.association.kendall_tau import kendall_tau


def kendall_by_size(x, y, sizes, min_group: int = 5) -> Dict[float, float]:
    """
    Kendall tau per suite size, as reported by Inozemtseva & Holmes (ICSE 2014): one
    correlation for each fixed suite size (they report these per size / as ranges, not
    averaged). Groups smaller than ``min_group`` or with constant scores/faults are skipped.
    """
    x, y, s = as_arrays(x, y, sizes)
    out: Dict[float, float] = {}
    for size in np.unique(s):
        m = s == size
        if m.sum() < min_group or is_constant(x[m]) or is_constant(y[m]):
            continue
        out[float(size)] = kendall_tau(x[m], y[m])[0]
    return out


def fixed_size_kendall(x, y, sizes, min_group: int = 5) -> float:
    """
    Kendall tau computed *inside* groups of equal suite size, then averaged weighted by
    group size. The per-size taus follow the fixed-size-suites design of Inozemtseva &
    Holmes (ICSE 2014); the weighted *average* is this project's one-number summary (the
    paper reports per-size values - see :func:`kendall_by_size`). Opposite-sign groups can
    cancel out, so inspect :func:`kendall_by_size` before interpreting a value near 0.
    Chen et al. (ASE 2020) call size stratification a crude approximation of partial
    correlation. Returns 0.0 if no group qualifies.
    """
    x, y, s = as_arrays(x, y, sizes)
    num = den = 0.0
    for size in np.unique(s):
        m = s == size
        if m.sum() < min_group or is_constant(x[m]) or is_constant(y[m]):
            continue
        num += m.sum() * kendall_tau(x[m], y[m])[0]
        den += m.sum()
    return float(num / den) if den > 0 else 0.0


register(MetaMetric("fixed_size_kendall", "size_control",
    lambda s, f, z: fixed_size_kendall(s, f, need_sizes(z)), True, needs_sizes=True,
    source=IH14, description="Kendall tau inside equal-size groups, averaged"))
