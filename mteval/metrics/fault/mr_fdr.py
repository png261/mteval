"""Mean per-MR fault detection rate over the MRs used by the suite (each MR judged only on."""

from typing import Any, Dict
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import LIU_MR_FDR
from mteval.metrics.fault._fdr import mr_fault_detection_rates


@register_metric("MR_FDR", category="fault_detection", source=LIU_MR_FDR)
class MRFaultDetectionRate(BaseAdequacyMetric):
    """
    Mean per-MR fault detection rate over the MRs used by the suite (each MR judged only on
    its own pairs in the suite). A mutant counts as detected when it is killed or crashed,
    as in Liu et al. (TSE 2014). Unlike MS_mt, which unions all pairs, this rewards suites
    whose individual MRs are each effective.
    """

    include_crashes = True

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        rates = mr_fault_detection_rates(telemetry, suite_indices, self.include_crashes)
        if not rates:
            return float("nan")  # no mutation data or no MR labels
        return float(np.mean([v["fdr"] for v in rates.values()]))
