"""
Unit tests for Meta-Analysis and Statistical Inferences.
"""

import numpy as np
from mteval.inference.random_effects import dersimonian_laird_meta_analysis
from mteval.inference.correlations import compute_spearman, compute_kendall, fisher_z_transform, inv_fisher_z
from mteval.inference.bootstrap import paired_bootstrap_ci
from mteval.inference.holm import holm_bonferroni_correction

def test_fisher_z_roundtrip():
    r = 0.85
    z = fisher_z_transform(r)
    r_back = inv_fisher_z(z)
    assert np.isclose(r, r_back)

def test_dersimonian_laird_homogeneous():
    # 3 subjects with identical correlation 0.90
    corrs = [0.90, 0.90, 0.90]
    samples = [100, 100, 100]
    res = dersimonian_laird_meta_analysis(corrs, samples)

    assert np.isclose(res["pooled_rho"], 0.90, atol=1e-3)
    assert res["i_squared"] == 0.0 # Zero heterogeneity when identical
    assert res["tau2"] == 0.0

def test_dersimonian_laird_heterogeneous():
    # Highly heterogeneous subjects
    corrs = [0.99, 0.40, 0.15, 0.80]
    samples = [500, 500, 500, 500]
    res = dersimonian_laird_meta_analysis(corrs, samples)

    assert res["i_squared"] > 90.0 # High heterogeneity
    assert res["q_stat"] > 10.0
    assert res["ci_95"][0] < res["pooled_rho"] < res["ci_95"][1]

def test_holm_bonferroni():
    # Highly significant vs non-significant
    p_vals = [0.0001, 0.01, 0.04, 0.50]
    rejected = holm_bonferroni_correction(p_vals, alpha=0.05)
    assert rejected[0] is True
    assert rejected[3] is False
