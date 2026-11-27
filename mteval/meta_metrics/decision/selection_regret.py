"""max(fault) - expected fault of the suite the metric would pick (argmax of score,"""

import numpy as np
from mteval.meta_metrics.base import MetaMetric, register
from mteval.provenance import novel
from mteval.meta_metrics._common import EPS, as_arrays


def selection_regret(scores, faults) -> float:
    """
    max(fault) - expected fault of the suite the metric would pick (argmax of score,
    averaged over ties). Lower is better; 0 means the metric always picks the best suite.
    """
    s, f = as_arrays(scores, faults)
    if len(s) == 0:
        return 0.0
    picked = np.abs(s - s.max()) <= EPS
    return float(max(0.0, f.max() - f[picked].mean()))


register(MetaMetric("selection_regret", "decision", lambda s, f, z: selection_regret(s, f), False,
    source=novel(), description="Fault lost by picking the max-score suite"))
