"""Branch coverage: fraction of branch outcomes taken by any execution in the suite."""

from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import ZHU97
from mteval.metrics.coverage._structural import _legacy_branch, _use_legacy, structural_coverage


@register_metric("C_branch", category="coverage", source=ZHU97)
class BranchCoverage(BaseAdequacyMetric):
    """Branch coverage: fraction of branch outcomes (true/false arms, switch cases,
    loop enter/exit) taken by any execution in the suite."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        if _use_legacy(telemetry, "branches"):
            return _legacy_branch(suite_indices, telemetry)
        return structural_coverage(suite_indices, telemetry, "branches")
