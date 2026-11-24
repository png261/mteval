"""
Test Adequacy Criteria package.
"""

from mteval.metrics.base import (
    BaseAdequacyMetric,
    register_metric,
    get_metric,
    list_metrics,
    METRIC_REGISTRY
)
# Import all implementations so decorator registers them
from mteval.metrics import coverage, metamorphic_coverage, kmr, exec_distance
from mteval.metrics.coverage import StatementCoverage, BranchCoverage, FunctionCoverage
from mteval.metrics.metamorphic_coverage import (
    MetamorphicLineCoverage,
    MetamorphicBranchCoverage,
    MetamorphicFunctionCoverage,
)
from mteval.metrics.kmr import KMRAdequacy, KMRCoverage
from mteval.metrics.differential import DifferentialCoverage, PairCoverage, SubsumptionCoverage
from mteval.metrics.diversity import (
    ExecutionDiversity,
    DistanceDiversity,
    InformationDiversity,
    CompositeAdequacy
)
from mteval.metrics.custom_divergence import DifferentialEntropyMetric
from mteval.metrics.baselines import (
    FollowupGainMetric,
    CommonPathMetric,
    HitCountDifferentialMetric,
    RandomBaselineMetric,
)

__all__ = [
    "BaseAdequacyMetric",
    "register_metric",
    "get_metric",
    "list_metrics",
    "METRIC_REGISTRY",
    "StatementCoverage",
    "BranchCoverage",
    "FunctionCoverage",
    "MetamorphicLineCoverage",
    "MetamorphicBranchCoverage",
    "MetamorphicFunctionCoverage",
    "KMRAdequacy",
    "KMRCoverage",
    "DifferentialCoverage",
    "PairCoverage",
    "SubsumptionCoverage",
    "ExecutionDiversity",
    "DistanceDiversity",
    "InformationDiversity",
    "CompositeAdequacy",
    "DifferentialEntropyMetric",
    "FollowupGainMetric",
    "CommonPathMetric",
    "HitCountDifferentialMetric",
    "RandomBaselineMetric",
]
