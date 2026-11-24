"""Run every registered meta-metric for one adequacy metric."""

from typing import Dict, List, Optional

import numpy as np

from mteval.meta_metrics._common import as_arrays
from mteval.meta_metrics.base import META_METRICS


def evaluate_all(
    scores,
    faults,
    sizes: Optional[np.ndarray] = None,
    names: Optional[List[str]] = None,
) -> Dict[str, float]:
    """
    Compute every registered meta-metric (or only ``names``) for one adequacy metric.
    Meta-metrics that need ``sizes`` are skipped when ``sizes`` is None.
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
    return out
