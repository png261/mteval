"""MC over functions."""

from mteval.metrics.base import register_metric
from mteval.references import BA_MC_FUNC
from mteval.metrics.metamorphic._mc import MCBase


@register_metric("MC_func", category="metamorphic", source=BA_MC_FUNC)
class MetamorphicFunctionCoverage(MCBase):
    """MC over functions."""
    key = "functions"
