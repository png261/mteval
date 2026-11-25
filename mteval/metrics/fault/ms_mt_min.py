"""Subsumption-aware MT mutation score over the minimal mutant set [Ammann14]. Redundant."""

from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import AMMANN_MIN
from mteval.metrics.fault._mutation import _suite_detection


@register_metric("MS_mt_min", category="mutation", source=AMMANN_MIN)
class MinimalMTMutationScore(BaseAdequacyMetric):
    """
    Subsumption-aware MT mutation score over the minimal mutant set [Ammann14]. Redundant
    (subsumed) mutants inflate ordinary mutation scores [Papadakis16]; this variant only
    counts minimal mutants. NaN when no minimal set is available (Subject derives one from the kill matrix when no subsumption file ships).

        MS_min(T) = |Killed(T) ∩ M_min| / |M_min|
    """

    include_crashes = False

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        data = _suite_detection(suite_indices, telemetry, self.include_crashes)
        minimal = telemetry.get("minimal_mask")
        if data is None or minimal is None:
            return float("nan")  # no minimal set available: undefined, not zero
        _, killed, valid = data
        minimal = np.asarray(minimal, dtype=bool) & valid
        n_min = int(minimal.sum())
        return float(np.count_nonzero(killed & minimal) / n_min) if n_min else float("nan")
