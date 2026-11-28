"""
Test adequacy metrics.

One module per metric, grouped by what the metric measures::

    coverage/      C_stmt, C_branch, C_func            (classic structural coverage)
    differential/  C_diff, C_pair, C_sub, C_diff_entropy
    metamorphic/   MC_line, MC_branch, MC_func         (Ba et al., Metamorphic Coverage)
    kmr/           A_kMR*, C_kMR*                      (Fu et al., k-MR criteria)
    distance/      SCMD ... BFHD, ED_*                 (execution-difference metrics)
    fault/         MR_FDR, MR_FDR_mr, FDR_pair, MS_mt*
    diversity/     D_exec, D_dist, D_info, A_comp, MR_div
    baselines/     reference points (C_gain, C_common, C_hit_diff, C_random)

Importing this package imports every metric, which registers it (see ``base.py``).
"""

from mteval.metrics.base import (
    BaseAdequacyMetric,
    register_metric,
    get_metric,
    list_metrics,
    METRIC_REGISTRY,
)

# Importing the groups registers every metric.
from mteval.metrics import (  # noqa: F401
    baselines, coverage, differential, distance, diversity, fault, kmr, metamorphic,
)

from mteval.metrics.coverage.c_stmt import StatementCoverage
from mteval.metrics.coverage.c_branch import BranchCoverage
from mteval.metrics.coverage.c_func import FunctionCoverage
from mteval.metrics.metamorphic.mc_line import MetamorphicLineCoverage
from mteval.metrics.metamorphic.mc_branch import MetamorphicBranchCoverage
from mteval.metrics.metamorphic.mc_func import MetamorphicFunctionCoverage
from mteval.metrics.kmr.a_kmr import KMRAdequacy
from mteval.metrics.kmr.c_kmr import KMRCoverage
from mteval.metrics.differential.c_diff import DifferentialCoverage
from mteval.metrics.differential.c_pair import PairCoverage
from mteval.metrics.differential.c_sub import SubsumptionCoverage
from mteval.metrics.differential.c_diff_entropy import DifferentialEntropyMetric
from mteval.metrics.diversity.d_exec import ExecutionDiversity
from mteval.metrics.diversity.d_dist import DistanceDiversity
from mteval.metrics.diversity.d_info import InformationDiversity
from mteval.metrics.diversity.a_comp import CompositeAdequacy
from mteval.metrics.diversity.mr_div import MRDiversity
from mteval.metrics.diversity._mr_div import mut_model, mr_diversity_matrix, mr_diversity_scores
from mteval.metrics.baselines.c_gain import FollowupGainMetric
from mteval.metrics.baselines.c_common import CommonPathMetric
from mteval.metrics.baselines.c_hit_diff import HitCountDifferentialMetric
from mteval.metrics.baselines.c_random import RandomBaselineMetric
from mteval.metrics.fault.ms_mt import MTMutationScore
from mteval.metrics.fault.ms_mt_crash import MTMutationScoreWithCrashes
from mteval.metrics.fault.ms_mt_rel import RelativeMTMutationScore
from mteval.metrics.fault.ms_mt_min import MinimalMTMutationScore
from mteval.metrics.fault._mutation import mutant_kill_report
from mteval.metrics.fault.mr_fdr import MRFaultDetectionRate
from mteval.metrics.fault.fdr_pair import PairFaultDetectionRate
from mteval.metrics.fault._fdr import mr_fault_detection_rates

__all__ = [
    "BaseAdequacyMetric", "register_metric", "get_metric", "list_metrics", "METRIC_REGISTRY",
    "StatementCoverage", "BranchCoverage", "FunctionCoverage",
    "MetamorphicLineCoverage", "MetamorphicBranchCoverage", "MetamorphicFunctionCoverage",
    "KMRAdequacy", "KMRCoverage",
    "DifferentialCoverage", "PairCoverage", "SubsumptionCoverage", "DifferentialEntropyMetric",
    "ExecutionDiversity", "DistanceDiversity", "InformationDiversity", "CompositeAdequacy",
    "MRDiversity", "mut_model", "mr_diversity_matrix", "mr_diversity_scores",
    "FollowupGainMetric", "CommonPathMetric", "HitCountDifferentialMetric", "RandomBaselineMetric",
    "MTMutationScore", "MTMutationScoreWithCrashes", "RelativeMTMutationScore",
    "MinimalMTMutationScore", "mutant_kill_report",
    "MRFaultDetectionRate", "PairFaultDetectionRate", "mr_fault_detection_rates",
]
