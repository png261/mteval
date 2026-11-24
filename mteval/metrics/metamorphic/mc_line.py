"""MC over lines (paper default)."""

from mteval.metrics.base import register_metric
from mteval.metrics.metamorphic._mc import MCBase


@register_metric("MC", category="metamorphic")
@register_metric("MC_line", category="metamorphic")
class MetamorphicLineCoverage(MCBase):
    """MC over lines (paper default)."""
    key = "lines"
