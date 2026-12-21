"""MT-aware mutation score: fraction of valid mutants for which at least one pair of the."""

from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import LIU_MS
from mteval.metrics.fault._mutation import _suite_detection


@register_metric("MS_mt", category="mutation", source=LIU_MS)
class MTMutationScore(BaseAdequacyMetric):
    """
    MT-aware mutation score: fraction of valid mutants for which at least one pair of the
    suite violates its MR.

        MS_mt(T) = |{m ∈ M_valid : ∃ t ∈ T, MR(t) violated on m}| / |M_valid|
    """

    include_crashes = False

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        data = _suite_detection(suite_indices, telemetry, self.include_crashes)
        if data is None:
            return float("nan")  # no mutation data: undefined, not zero
        _, killed, valid = data
        n_valid = int(valid.sum())
        return float(np.count_nonzero(killed & valid) / n_valid) if n_valid else float("nan")  # no valid mutant: undefined
