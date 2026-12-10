"""
Meta-metrics: statistics that judge how good an *adequacy metric* is.

Setting: for ``n`` test suites we know the adequacy ``scores`` a metric gave them, how effective
they really are (``faults``: mutation or real-defect score) and, optionally, their ``sizes``
(a classic confounder). A meta-metric turns ``(scores, faults[, sizes])`` into one number that
says how well the adequacy metric predicts fault detection.

One module per meta-metric, grouped by what it measures::

    association/     kendall_tau, spearman_rho, pearson_r, distance_corr, mutual_info
    size_control/    partial_spearman, partial_kendall, fixed_size_kendall, incremental_r2, logistic_gain
    binary_outcome/  point_biserial, rank_biserial
    decision/        concordance_ratio, a12_median_split, auc_roc, top10_precision, selection_regret
    diagnostic/      false_security_rate, saturation_rate, false_alarm_rate
    dispersion/      coeff_of_variation
    extras/          helpers that are not part of ``evaluate_all``

Every function is pure and returns ``0.0`` (or the documented neutral value) for degenerate
input, so callers never have to special-case NaN. ``evaluate_all`` runs the registry
(:data:`META_METRICS`).
"""

from mteval.meta_metrics.base import META_METRICS, MetaMetric, register

from mteval.meta_metrics.association import kendall_tau, spearman_rho, pearson_r, distance_correlation, mutual_information
from mteval.meta_metrics.size_control import partial_spearman, partial_kendall, kendall_by_size, fixed_size_kendall, incremental_r2, logistic_gain
from mteval.meta_metrics.binary_outcome import point_biserial, rank_biserial, per_fault_correlation, per_fault_point_biserial, per_fault_rank_biserial, suite_fault_matrix
from mteval.meta_metrics.decision import concordance_ratio, a12_median_split, auc_roc, top_k_precision, selection_regret
from mteval.meta_metrics.diagnostic import false_security_rate, saturation_rate, false_alarm_rate
from mteval.meta_metrics.dispersion import coefficient_of_variation
from mteval.meta_metrics.extras import max_attainable_tau, fault_resolution, fix_location_overlap, normalized_effectiveness, suite_normalized_effectiveness, paired_delta_tau
from mteval.meta_metrics.evaluate import evaluate_all

__all__ = ["META_METRICS", "MetaMetric", "register", "evaluate_all", "kendall_tau", "spearman_rho", "pearson_r", "distance_correlation", "mutual_information", "partial_spearman", "partial_kendall", "kendall_by_size", "fixed_size_kendall", "incremental_r2", "logistic_gain", "point_biserial", "rank_biserial", "per_fault_correlation", "per_fault_point_biserial", "per_fault_rank_biserial", "suite_fault_matrix", "concordance_ratio", "a12_median_split", "auc_roc", "top_k_precision", "selection_regret", "false_security_rate", "saturation_rate", "false_alarm_rate", "coefficient_of_variation", "max_attainable_tau", "fault_resolution", "fix_location_overlap", "normalized_effectiveness", "suite_normalized_effectiveness", "paired_delta_tau"]
