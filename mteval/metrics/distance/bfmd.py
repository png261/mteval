"""BFMD (Cao, Zhou & Chen, QSIC 2013): sum_i |x_i - x'_i| on raw hit counts, branches; mean over the suite's MGs."""

from mteval.metrics.base import register_metric
from mteval.references import CAO
from mteval.metrics.distance._base import EDBase


@register_metric("BFMD", category="exec_distance_cao", source=CAO)
class BFMD(EDBase):
    """Cao et al. (QSIC 2013) BFMD: mean over the suite's MGs."""
    kind = "fmd"
    key = "branches"
    count_key = "branch_counts"
    agg = "mean"
