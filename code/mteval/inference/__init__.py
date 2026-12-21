"""Statistical inference over adequacy-metric results: pooling, bootstrap, multiple testing, reporting."""

from mteval.inference.correlations import compute_spearman, compute_kendall, fisher_z_transform, inv_fisher_z
from mteval.inference.random_effects import dersimonian_laird_meta_analysis
from mteval.inference.bootstrap import paired_bootstrap_ci
from mteval.inference.holm import holm_adjusted_pvalues, holm_bonferroni_correction
from mteval.inference.reporter import print_meta_analysis_table, export_latex_table

__all__ = [
    "compute_spearman", "compute_kendall", "fisher_z_transform", "inv_fisher_z",
    "dersimonian_laird_meta_analysis", "paired_bootstrap_ci",
    "holm_adjusted_pvalues", "holm_bonferroni_correction",
    "print_meta_analysis_table", "export_latex_table",
]
