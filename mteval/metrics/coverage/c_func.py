"""Function coverage: fraction of functions invoked at least once."""

from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import ZHU97
from mteval.metrics.coverage._structural import _legacy_func, _use_legacy, structural_coverage


@register_metric("C_func", category="coverage", source=ZHU97)
class FunctionCoverage(BaseAdequacyMetric):
    """Function coverage: fraction of functions invoked at least once."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        if _use_legacy(telemetry, "functions"):
            return _legacy_func(suite_indices, telemetry)
        return structural_coverage(suite_indices, telemetry, "functions")
