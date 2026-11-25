"""ED_cosine / ED_cosine_max: 1 - cos(a, b) on raw hit-count vectors, mean / max over the suite's MGs."""

from mteval.metrics.base import register_metric
from mteval.provenance import novel
from mteval.metrics.distance._base import EDBase


@register_metric("ED_cosine", category="exec_distance", source=novel())
class EDCosine(EDBase):
    """Mean over MGs of the cosine source/follow-up execution distance."""
    kind = "cosine"
    agg = "mean"


@register_metric("ED_cosine_max", category="exec_distance", source=novel())
class EDCosineMax(EDBase):
    """Max over MGs of the cosine source/follow-up execution distance."""
    kind = "cosine"
    agg = "max"
