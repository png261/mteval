"""
Meta-analysis and statistical inference package.
"""

from mteval.meta_analysis.correlations import (
    compute_spearman,
    compute_kendall,
    fisher_z_transform,
    inv_fisher_z,
)
from mteval.meta_analysis.random_effects import dersimonian_laird_meta_analysis
from mteval.meta_analysis.bootstrap import paired_bootstrap_ci, holm_bonferroni_correction
from mteval.meta_analysis.reporter import print_meta_analysis_table, export_latex_table

__all__ = [
    "compute_spearman",
    "compute_kendall",
    "fisher_z_transform",
    "inv_fisher_z",
    "dersimonian_laird_meta_analysis",
    "paired_bootstrap_ci",
    "holm_bonferroni_correction",
    "print_meta_analysis_table",
    "export_latex_table",
]
