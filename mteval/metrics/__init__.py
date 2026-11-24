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
from mteval.metrics.coverage import StatementCoverage, BranchCoverage, FunctionCoverage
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
# State-of-the-art criteria from the literature
from mteval.metrics.metamorphic_coverage import (
    MetamorphicCoverage,
    ExecutionManhattanDistance,
    ExecutionJaccardDistance,
)
from mteval.metrics.mr_coverage import KMRCoverage, MRCoverage
from mteval.metrics.diagnosability import DDUMetric, DDUDensity, DDUDiversity, DDUUniqueness
from mteval.metrics.diameter import SetDiameterMetric

__all__ = [
    "BaseAdequacyMetric",
    "register_metric",
    "get_metric",
    "list_metrics",
    "METRIC_REGISTRY",
    "StatementCoverage",
    "BranchCoverage",
    "FunctionCoverage",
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
    "MetamorphicCoverage",
    "ExecutionManhattanDistance",
    "ExecutionJaccardDistance",
    "KMRCoverage",
    "MRCoverage",
    "DDUMetric",
    "DDUDensity",
    "DDUDiversity",
    "DDUUniqueness",
    "SetDiameterMetric",
]
