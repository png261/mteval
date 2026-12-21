"""Line / statement coverage: |U_i Cov(t_src_i) ∪ Cov(t_fol_i)| / |Lines|."""

from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import ZHU97
from mteval.metrics.coverage._structural import structural_coverage


@register_metric("C_line", category="coverage", source=ZHU97)
@register_metric("C_stmt", category="coverage", source=ZHU97)
class StatementCoverage(BaseAdequacyMetric):
    """Line / statement coverage: |U_i Cov(t_src_i) ∪ Cov(t_fol_i)| / |Lines|."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        return structural_coverage(suite_indices, telemetry, "lines")
