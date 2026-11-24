"""MC over functions."""

from mteval.metrics.base import register_metric
from mteval.metrics.metamorphic._mc import MCBase


@register_metric("MC_func", category="metamorphic")
class MetamorphicFunctionCoverage(MCBase):
    """MC over functions."""
    key = "functions"
