"""Project variants of Metamorphic Coverage (novel, not in Ba et al.): per-MR MC and pair-level MC.

MC_perMR    MC computed separately for each MR present in the suite, then averaged over those MRs:
            mean_m |U_{t in T_m} Cov(t_a) xor Cov(t_b)| / |lines|. Within-MR suites (one MR) give MC_line.
MC_pairmean mean over the suite's pairs of |Cov(t_a) xor Cov(t_b)| / |lines|: how much each pair differs
            on average, instead of the union over the suite (so it does not grow with suite size).
"""

from typing import Any, Dict

import numpy as np

from mteval.metrics._common import get_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


def _xor_rows(suite_indices: np.ndarray, telemetry: Dict[str, Any]):
    arms = get_arms(telemetry, "lines", suite_indices)
    if arms is None:
        return None
    src, fol = arms
    if fol is None or src.shape[1] == 0:
        return None
    return (src > 0) ^ (fol > 0)


@register_metric("MC_perMR", category="metamorphic", source=novel("per-MR MC, averaged over the MRs in the suite"))
class MCPerMR(BaseAdequacyMetric):
    """Mean over the suite's MRs of that MR's MC (line level)."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        idx = np.asarray(suite_indices, dtype=np.intp)
        mr_ids = telemetry.get("mr_ids")
        x = _xor_rows(idx, telemetry)
        if x is None or mr_ids is None:
            return float("nan")
        labels = np.asarray(mr_ids)[idx]
        return float(np.mean([np.mean(np.any(x[labels == m], axis=0)) for m in np.unique(labels)]))


@register_metric("MC_pairmean", category="metamorphic", source=novel("mean pair-level MC instead of the suite union"))
class MCPairMean(BaseAdequacyMetric):
    """Mean over the suite's pairs of the share of lines run by exactly one side."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        x = _xor_rows(np.asarray(suite_indices, dtype=np.intp), telemetry)
        if x is None:
            return float("nan")
        return float(np.mean(np.mean(x, axis=1))) if len(x) else 0.0
