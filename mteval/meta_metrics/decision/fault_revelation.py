"""Fault revelation lift at high adequacy (adapted from Chekam et al., ICSE 2017).

For each fault (mutant), P(revealed | suite in the metric's top q) - P(revealed | any suite), averaged over
the faults that some suite reveals. Positive = the metric's best-scoring suites reveal faults more often than
an average suite. With one binary outcome per suite (a single real fault) it is the same lift for that fault.
"""

import numpy as np

from mteval.meta_metrics._common import as_arrays, is_constant
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import CHEKAM17


def top_mask(scores, q: float = 0.10) -> np.ndarray:
    """Suites whose score is at or above the (1-q) quantile (ties at the cut-off included)."""
    s = np.asarray(scores, float)
    return s >= np.quantile(s, 1.0 - q)


def revelation_lift(scores, revealed, q: float = 0.10) -> float:
    """scores: (S,); revealed: (S,) or (S, F) bool, suite x fault. Mean over faults of the top-q lift."""
    s = np.asarray(scores, float)
    r = np.asarray(revealed, bool)
    if r.ndim == 1:
        r = r[:, None]
    if len(s) == 0 or is_constant(s):
        return float("nan")
    r = r[:, r.any(axis=0)]  # faults no suite reveals carry no information
    if r.shape[1] == 0:
        return float("nan")
    top = top_mask(s, q)
    return float(np.mean(r[top].mean(axis=0) - r.mean(axis=0)))


def _binary(scores, faults, sizes):
    s, f = as_arrays(scores, faults)
    return revelation_lift(s, f > 0, 0.10)


register(MetaMetric("fault_revelation_lift", "decision", _binary, True, source=CHEKAM17,
    description="P(fault revealed | metric top-10%) - P(revealed); per fault when a suite x fault matrix is given"))
