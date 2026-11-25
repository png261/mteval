"""Common Path Coverage (cov_common / C_common): |U (Cov(t_src) ∩ Cov(t_fol))| / N_entities. NaN when paired data is missing."""

from typing import Dict, Any
import numpy as np
from mteval.metrics._common import paired_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


@register_metric("cov_common", category="baseline_coverage", source=novel())
@register_metric("C_common", category="baseline_coverage", source=novel())
class CommonPathMetric(BaseAdequacyMetric):
    """Common Path Coverage (cov_common / C_common): |U (Cov(t_src) ∩ Cov(t_fol))| / N_entities. NaN when paired data is missing."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = paired_arms(telemetry, suite_indices)
        if arms is None:
            return float("nan")
        src, fol = arms
        return float(np.mean(np.any((src > 0) & (fol > 0), axis=0)))
