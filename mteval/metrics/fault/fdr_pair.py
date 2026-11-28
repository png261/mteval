"""Pair-level fault detection rate: fraction of (pair, valid mutant) combinations in which."""

from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel
from mteval.metrics.fault._mutation import detection_matrix, valid_mask


@register_metric("FDR_pair", category="fault_detection", source=novel())
class PairFaultDetectionRate(BaseAdequacyMetric):
    """
    Pair-level fault detection rate: fraction of (pair, valid mutant) combinations in which
    the pair reveals the mutant, i.e. the expected share of mutants a randomly chosen pair
    of the suite detects.

        FDR_pair(T) = (1 / (|T| · |M|)) · Σ_{t ∈ T} |{m ∈ M : t kills m}|
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        det = detection_matrix(telemetry)
        suite = np.asarray(suite_indices, dtype=int)
        if det is None:
            return float("nan")
        if len(suite) == 0:
            return 0.0
        det = det[valid_mask(telemetry, det.shape[0])]
        if det.shape[0] == 0:
            return float("nan")
        return float(det[:, suite].mean())
