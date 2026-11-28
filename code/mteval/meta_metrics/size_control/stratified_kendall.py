"""Kendall tau at (roughly) equal adequacy, adapted from Chen et al. (ASE 2020).

Suites are grouped into quantile strata of a control variable (for example baseline line coverage, or size),
Kendall tau-b between metric and fault detection is computed inside each stratum, and the strata are averaged
weighted by their size. A metric that only re-expresses the control scores about 0.
"""

import numpy as np

from mteval.meta_metrics._common import as_arrays, is_constant
from mteval.meta_metrics.association.kendall_tau import kendall_tau
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import CHEN20_STRAT


def stratified_kendall(x, y, control, n_bins: int = 5, min_group: int = 8) -> float:
    x, y, c = as_arrays(x, y, control)
    if len(x) < min_group:
        return float("nan")
    edges = np.unique(np.quantile(c, np.linspace(0, 1, n_bins + 1)))
    if len(edges) < 2:
        return float("nan")  # control is constant: no strata
    bins = np.clip(np.searchsorted(edges, c, side="right") - 1, 0, len(edges) - 2)
    num = den = 0.0
    for b in np.unique(bins):
        m = bins == b
        if m.sum() < min_group or is_constant(x[m]) or is_constant(y[m]):
            continue
        num += m.sum() * kendall_tau(x[m], y[m])[0]
        den += m.sum()
    return float(num / den) if den else float("nan")


register(MetaMetric("adequacy_stratified_kendall", "size_control",
    lambda s, f, z: stratified_kendall(s, f, z), True, needs_sizes=True, source=CHEN20_STRAT,
    description="Kendall tau inside quantile strata of a control (pass coverage or size as the third argument)"))
