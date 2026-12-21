"""Subsumption-aware MT mutation score over the minimal mutant set [Ammann14]. Redundant."""

from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.metrics.fault._mutation import drop_excluded_pairs
from mteval.references import AMMANN_MIN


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
        minimal = telemetry.get("minimal_mask")
        strict = telemetry.get("kill_matrix_strict")
        if minimal is None or strict is None:
            return float("nan")  # undefined, not zero
        det = drop_excluded_pairs(np.asarray(strict, dtype=bool), telemetry)
        suite = np.asarray(suite_indices, dtype=int)
        killed = det[:, suite].any(axis=1) if len(suite) else np.zeros(det.shape[0], dtype=bool)
        valid = telemetry.get("mutant_valid")
        valid = np.ones(det.shape[0], dtype=bool) if valid is None else np.asarray(valid, dtype=bool)
        minimal = np.asarray(minimal, dtype=bool) & valid
        n_min = int(minimal.sum())
        return float(np.count_nonzero(killed & minimal) / n_min) if n_min else float("nan")
