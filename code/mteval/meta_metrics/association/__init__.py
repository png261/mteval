"""association meta-metrics (one module per meta-metric)."""

from mteval.meta_metrics.association.kendall_tau import kendall_tau
from mteval.meta_metrics.association.spearman_rho import spearman_rho
from mteval.meta_metrics.association.pearson_r import pearson_r
from mteval.meta_metrics.association.distance_corr import distance_correlation
from mteval.meta_metrics.association.mutual_info import mutual_information

__all__ = ["kendall_tau", "spearman_rho", "pearson_r", "distance_correlation", "mutual_information"]
