"""ED_jaccard / ED_jaccard_max: 1 - |A ∩ B| / |A ∪ B| on covered-line sets, mean / max over the suite's MGs."""

from mteval.metrics.base import register_metric
from mteval.provenance import novel
from mteval.metrics.distance._base import EDBase


@register_metric("ED_jaccard", category="exec_distance", source=novel())
class EDJaccard(EDBase):
    """Mean over MGs of the jaccard source/follow-up execution distance."""
    kind = "jaccard"
    agg = "mean"


@register_metric("ED_jaccard_max", category="exec_distance", source=novel())
class EDJaccardMax(EDBase):
    """Max over MGs of the jaccard source/follow-up execution distance."""
    kind = "jaccard"
    agg = "max"
