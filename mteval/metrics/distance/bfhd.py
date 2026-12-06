"""BFHD (Cao, Zhou & Chen, QSIC 2013): sum_i [x_i != x'_i] on raw hit counts, branches; mean over the suite's MGs."""

from mteval.metrics.base import register_metric
from mteval.references import CAO
from mteval.metrics.distance._base import EDBase


@register_metric("BFHD", category="exec_distance_cao", source=CAO)
class BFHD(EDBase):
    """Cao et al. (QSIC 2013) BFHD: mean over the suite's MGs."""
    kind = "fhd"
    key = "branches"
    count_key = "branch_counts"
    agg = "mean"
