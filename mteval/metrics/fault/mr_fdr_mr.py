"""MR_FDR counting MR violations only (crashes / timeouts ignored)."""

from mteval.metrics.base import register_metric
from mteval.references import LIU_MR_FDR
from mteval.metrics.fault.mr_fdr import MRFaultDetectionRate


@register_metric("MR_FDR_mr", category="fault_detection", source=LIU_MR_FDR)
class MRFaultDetectionRateViolationsOnly(MRFaultDetectionRate):
    """MR_FDR counting MR violations only (crashes / timeouts ignored)."""

    include_crashes = False
