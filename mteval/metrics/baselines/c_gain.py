"""Follow-up Code Coverage Gain (followup_gain / C_gain): |U (Cov(t_fol) \\ Cov(t_src))| / N_entities. NaN when paired data is missing."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import paired_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


@register_metric("followup_gain", category="baseline_metamorphic", source=novel())
@register_metric("C_gain", category="baseline_metamorphic", source=novel())
class FollowupGainMetric(BaseAdequacyMetric):
    """Follow-up Code Coverage Gain (followup_gain / C_gain): |U (Cov(t_fol) \\ Cov(t_src))| / N_entities. NaN when paired data is missing."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = paired_arms(telemetry, suite_indices)
        if arms is None:
            return float("nan")
        src, fol = arms
        return float(np.mean(np.any((fol > 0) & ~(src > 0), axis=0)))
