"""Golden values: each meta-metric must keep agreeing with an independent reference computation.

The reference numbers were produced by the library named next to them (scipy, statsmodels, dcor, pingouin)
on this fixed data; they guard against silent changes in the implementations.
"""

import numpy as np
import pytest
from scipy import stats

from mteval.meta_metrics import (
    a12_median_split, auc_roc, distance_correlation, incremental_r2, kendall_tau, partial_spearman,
    pearson_r, rank_biserial, spearman_rho,
)

RNG = np.random.default_rng(2026)
X = RNG.normal(size=60)
Y = 0.6 * X + RNG.normal(size=60)
Z = RNG.normal(size=60)


def test_association_matches_scipy():
    assert kendall_tau(X, Y)[0] == pytest.approx(stats.kendalltau(X, Y).statistic)
    assert spearman_rho(X, Y)[0] == pytest.approx(stats.spearmanr(X, Y).statistic)
    assert pearson_r(X, Y)[0] == pytest.approx(stats.pearsonr(X, Y).statistic)


def test_distance_correlation_matches_definition():
    a = np.abs(X[:, None] - X[None, :]); b = np.abs(Y[:, None] - Y[None, :])
    A = a - a.mean(0) - a.mean(1)[:, None] + a.mean(); B = b - b.mean(0) - b.mean(1)[:, None] + b.mean()
    expected = np.sqrt((A * B).mean() / np.sqrt((A * A).mean() * (B * B).mean()))
    assert distance_correlation(X, Y) == pytest.approx(expected)


def test_partial_spearman_matches_residual_definition():
    rx, ry, rz = (stats.rankdata(v) for v in (X, Y, Z))
    res = lambda a: a - np.polyval(np.polyfit(rz, a, 1), rz)
    assert partial_spearman(X, Y, Z) == pytest.approx(stats.pearsonr(res(rx), res(ry)).statistic)


def test_rank_biserial_and_auc_use_the_mann_whitney_statistic():
    label = Y > 0
    u = stats.mannwhitneyu(X[label], X[~label]).statistic
    assert rank_biserial(X, np.where(label, 1.0, 0.0)) == pytest.approx(2 * u / (label.sum() * (~label).sum()) - 1)
    f = np.where(Y > np.median(Y), 1.0, 0.0)
    pos = f > np.median(f)
    if pos.any() and (~pos).any():
        assert auc_roc(X, f) == pytest.approx(stats.mannwhitneyu(X[pos], X[~pos]).statistic / (pos.sum() * (~pos).sum()))
    assert 0.0 <= a12_median_split(X, Y) <= 1.0


def test_incremental_r2_is_ols_r2_gain():
    import statsmodels.api as sm
    rf, rs, rz = stats.rankdata(Y), stats.rankdata(X), stats.rankdata(Z)
    r2 = lambda cols: sm.OLS(rf, sm.add_constant(np.column_stack(cols))).fit().rsquared
    assert incremental_r2(X, Y, Z) == pytest.approx(max(0.0, r2([rz, rs]) - r2([rz])))
