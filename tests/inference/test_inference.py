"""
Unit tests for Meta-Analysis and Statistical Inferences.
"""

import numpy as np
from mteval.inference.random_effects import dersimonian_laird_meta_analysis
from mteval.inference.correlations import compute_spearman, compute_kendall, fisher_z_transform, inv_fisher_z
from mteval.inference.bootstrap import paired_bootstrap_ci
from mteval.inference.holm import holm_bonferroni_correction
import pytest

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


# ----------------------------------------------------------------------- stats
def test_fisher_inverse_does_not_overflow():
    from mteval.inference.correlations import inv_fisher_z, fisher_z_transform
    assert inv_fisher_z(400.0) == pytest.approx(1.0)
    assert inv_fisher_z(fisher_z_transform(0.5)) == pytest.approx(0.5)


def test_dersimonian_laird_pvalue_and_keys():
    from mteval.inference.random_effects import dersimonian_laird_meta_analysis as dl
    res = dl([0.9, 0.1, 0.8, 0.0, 0.95], [60] * 5)
    assert 0 < res["p_value"] < 1e-15            # was exactly 0.0 with 1 - cdf
    assert dl([0.3], [50])["num_subjects"] == 1 and dl([], [])["num_subjects"] == 0
    assert np.isnan(dl([], [])["pooled_rho"])        # nothing to pool is undefined, not rho = 0
    # undefined (NaN) subjects are excluded, not imputed
    assert dl([0.5, float("nan"), 0.5], [50, 50, 50])["num_subjects"] == 2
    with pytest.raises(ValueError):
        dl([0.1, 0.2], [10])


def test_holm_and_bootstrap_wrappers():
    rej = holm_bonferroni_correction([0.0001, float("nan"), 0.04, 0.5])
    assert rej == [True, False, False, False] and all(type(v) is bool for v in rej)
    x = np.arange(30.0)
    obs, lo, hi = paired_bootstrap_ci(x + 1.0 + np.sin(x), x)
    assert lo < obs < hi
    assert paired_bootstrap_ci(x + 1.0, x) == (1.0, 1.0, 1.0)


def test_latex_export_escapes_metric_names(tmp_path):
    from mteval.inference.reporter import export_latex_table, tex_escape
    assert tex_escape("C_stmt & 100%") == r"C\_stmt \& 100\%"
    out = tmp_path / "t.tex"
    export_latex_table({"C_stmt": {"ci_95": [0, 1], "p_value": 0.01, "pooled_rho": .1, "q_stat": 1, "i_squared": 0}}, out)
    text = out.read_text()
    assert r"\texttt{C\_stmt}" in text and "booktabs" in text
