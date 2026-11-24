"""MC over branch outcomes."""

from mteval.metrics.base import register_metric
from mteval.metrics.metamorphic._mc import MCBase


@register_metric("MC_branch", category="metamorphic")
class MetamorphicBranchCoverage(MCBase):
    """MC over branch outcomes."""
    key = "branches"
