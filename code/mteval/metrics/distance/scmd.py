"""SCMD (Cao, Zhou & Chen, QSIC 2013): sum_i |x_i - x'_i| with x_i in {0,1} (covered or not), statements; mean over the suite's MGs."""

from mteval.metrics.base import register_metric
from mteval.references import CAO
from mteval.metrics.distance._base import EDBase


@register_metric("SCMD", category="exec_distance_cao", source=CAO)
class SCMD(EDBase):
    """Cao et al. (QSIC 2013) SCMD: mean over the suite's MGs."""
    kind = "cmd"
    key = "lines"
    agg = "mean"
