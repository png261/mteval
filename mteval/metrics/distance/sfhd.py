"""SFHD (Cao, Zhou & Chen, QSIC 2013): sum_i [x_i != x'_i] on raw hit counts, statements; mean over the suite's MGs."""

from mteval.metrics.base import register_metric
from mteval.references import CAO
from mteval.metrics.distance._base import EDBase


@register_metric("SFHD", category="exec_distance_cao", source=CAO)
class SFHD(EDBase):
    """Cao et al. (QSIC 2013) SFHD: mean over the suite's MGs."""
    kind = "fhd"
    key = "lines"
    count_key = "line_counts"
    agg = "mean"
