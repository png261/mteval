"""MC over branch outcomes."""

from mteval.metrics.base import register_metric
from mteval.references import BA_MC_BRANCH
from mteval.metrics.metamorphic._mc import MCBase


@register_metric("MC_branch", category="metamorphic", source=BA_MC_BRANCH)
class MetamorphicBranchCoverage(MCBase):
    """MC over branch outcomes."""
    key = "branches"
