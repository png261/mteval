"""ED_edit / ED_edit_max: normalized Levenshtein distance on ordered execution traces (needs telemetry['traces']), mean / max over the suite's MGs."""

from mteval.metrics.base import register_metric
from mteval.provenance import novel
from mteval.metrics.distance._base import EDBase


@register_metric("ED_edit", category="exec_distance", source=novel())
class EDEdit(EDBase):
    """Mean over MGs of the edit source/follow-up execution distance."""
    kind = "edit"
    agg = "mean"


@register_metric("ED_edit_max", category="exec_distance", source=novel())
class EDEditMax(EDBase):
    """Max over MGs of the edit source/follow-up execution distance."""
    kind = "edit"
    agg = "max"
