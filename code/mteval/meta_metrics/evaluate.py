"""Run every registered meta-metric for one adequacy metric."""

from typing import Dict, List, Optional

import numpy as np

from mteval.meta_metrics._common import as_arrays
from mteval.meta_metrics.base import META_METRICS
from mteval.meta_metrics.extras.max_attainable_tau import max_attainable_tau


def evaluate_all(
    scores,
    faults,
    sizes: Optional[np.ndarray] = None,
    names: Optional[List[str]] = None,
    include_bound: bool = False,
) -> Dict[str, float]:
    """
    Compute every registered meta-metric (or only ``names``) for one adequacy metric.
    Meta-metrics that need ``sizes`` are skipped when ``sizes`` is None.

    Ties in ``faults`` cap every Kendall tau below 1. With ``include_bound=True`` the result also holds
    ``max_attainable_tau`` (the cap) so a tau can be read relative to it.
    """
    s, f = as_arrays(scores, faults)
    z = None if sizes is None else as_arrays(sizes)[0]
    out: Dict[str, float] = {}
    for name, mm in META_METRICS.items():
        if names is not None and name not in names:
            continue
        if mm.needs_sizes and z is None:
            continue
        out[name] = float(mm.func(s, f, z))
    if include_bound:
        out["max_attainable_tau"] = max_attainable_tau(f)
    return out
