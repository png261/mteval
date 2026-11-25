"""Suite-level MR diversity: mean MUT-model diversity over all pairs of distinct MRs used."""

from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import XIE_MUT
from mteval.metrics.diversity._mr_div import mr_diversity_matrix, mut_model


@register_metric("MR_div", category="mr_diversity", source=XIE_MUT)
class MRDiversity(BaseAdequacyMetric):
    """
    Suite-level MR diversity: mean MUT-model diversity over all pairs of distinct MRs used
    by the suite (kill sets computed from the suite's own pairs). 0.0 when the suite uses
    fewer than two MRs.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        model = mut_model(telemetry, suite_indices)
        if model is None or len(model[0]) < 2:
            return 0.0
        div = mr_diversity_matrix(model[1])
        upper = div[np.triu_indices(len(model[0]), k=1)]
        return float(np.mean(upper))
