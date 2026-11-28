"""BCMD (Cao, Zhou & Chen, QSIC 2013): sum_i |x_i - x'_i| with x_i in {0,1}, branches; mean over the suite's MGs."""

from mteval.metrics.base import register_metric
from mteval.references import CAO_BCMD
from mteval.metrics.distance._base import EDBase


@register_metric("BCMD", category="exec_distance_cao", source=CAO_BCMD)
class BCMD(EDBase):
    """Cao et al. (QSIC 2013) BCMD: mean over the suite's MGs."""
    kind = "cmd"
    key = "branches"
    agg = "mean"
