"""MC over lines (paper default)."""

from mteval.metrics.base import register_metric
from mteval.references import BA_MC_LINE
from mteval.metrics.metamorphic._mc import MCBase


@register_metric("MC", category="metamorphic", source=BA_MC_LINE)
@register_metric("MC_line", category="metamorphic", source=BA_MC_LINE)
class MetamorphicLineCoverage(MCBase):
    """MC over lines (paper default)."""
    key = "lines"
