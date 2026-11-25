"""ED_weighted / ED_weighted_max: weighted-Jaccard (Ruzicka) distance on log2(1 + hit counts), mean / max over the suite's MGs."""

from mteval.metrics.base import register_metric
from mteval.provenance import novel
from mteval.metrics.distance._base import EDBase


@register_metric("ED_weighted", category="exec_distance", source=novel())
class EDWeighted(EDBase):
    """Mean over MGs of the weighted source/follow-up execution distance."""
    kind = "weighted"
    agg = "mean"


@register_metric("ED_weighted_max", category="exec_distance", source=novel())
class EDWeightedMax(EDBase):
    """Max over MGs of the weighted source/follow-up execution distance."""
    kind = "weighted"
    agg = "max"
