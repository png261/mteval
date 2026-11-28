"""Relative MT-aware mutation score: denominator = valid mutants killed by the whole pair."""

from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel
from mteval.metrics.fault._mutation import _suite_detection


@register_metric("MS_mt_rel", category="mutation", source=novel())
class RelativeMTMutationScore(BaseAdequacyMetric):
    """
    Relative MT-aware mutation score: denominator = valid mutants killed by the whole pair
    pool. Mutants no pair can kill are treated as (likely) equivalent and excluded.

        MS_rel(T) = |Killed(T) ∩ Killed(P)| / |Killed(P)|
    """

    include_crashes = False

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        data = _suite_detection(suite_indices, telemetry, self.include_crashes)
        if data is None:
            return float("nan")  # no mutation data: undefined, not zero
        det, killed, valid = data
        killable = det.any(axis=1) & valid
        n_killable = int(killable.sum())
        return float(np.count_nonzero(killed & killable) / n_killable) if n_killable else float("nan")  # nothing killable: undefined
