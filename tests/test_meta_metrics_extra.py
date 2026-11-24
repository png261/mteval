"""
Tests for the binary-outcome, bounds and metamorphic-testing-style meta-metrics.
Expected values are derived by hand.
"""

import numpy as np
import pytest

from mteval.meta_analysis import meta_metrics as mm


def test_rank_biserial_extremes():
    f = np.array([0.0, 0.0, 0.0, 1.0, 1.0, 1.0])
    assert mm.rank_biserial(np.arange(6.0), f) == pytest.approx(1.0)
    assert mm.rank_biserial(-np.arange(6.0), f) == pytest.approx(-1.0)
    assert mm.rank_biserial(np.ones(6), f) == 0.0
    # one overlapping pair: pos {3,5} neg {1,2,4}... scores [1,2,4,3,5,6] -> 8 of 9 pos>neg pairs
    s = np.array([1.0, 2.0, 4.0, 3.0, 5.0, 6.0])
    assert mm.rank_biserial(s, f) == pytest.approx(2 * (8 / 9) - 1)


def test_point_biserial_matches_pearson_on_binary_label():
    f = np.array([0.0, 0.0, 0.0, 1.0, 1.0, 1.0])
    s = np.arange(6.0)
    assert mm.point_biserial(s, f) == pytest.approx(np.corrcoef(s, f)[0, 1])


def test_binary_label_has_no_median_fallback():
    f = np.array([0.2, 0.4, 0.6, 0.8])  # every suite detects -> one class -> neutral (Just et al.)
    assert mm.rank_biserial(np.arange(4.0), f) == 0.0
    assert mm.point_biserial(np.arange(4.0), f) == 0.0
    assert mm.rank_biserial(np.arange(4.0), np.ones(4)) == 0.0  # genuinely constant -> neutral


def test_logistic_gain_detects_real_signal_not_size_proxy():
    rng = np.random.default_rng(20)
    size = np.repeat([10.0, 20.0, 30.0, 40.0], 100)
    quality = rng.normal(size=size.shape)
    p = 1 / (1 + np.exp(-(0.05 * (size - 25) + 1.5 * quality)))
    faults = (rng.random(size.shape) < p).astype(float)
    real = quality + 0.3 * rng.normal(size=size.shape)
    proxy = size + rng.normal(0, 2, size.shape)
    assert mm.logistic_gain(real, faults, size) > 0.1
    assert mm.logistic_gain(proxy, faults, size) < 0.02
    assert mm.logistic_gain(np.ones(400), faults, size) == 0.0
    assert mm.logistic_gain(real, np.zeros(400), size) == 0.0


def test_max_attainable_tau_hand_computed():
    # 6 suites, fault values {0,0,0,1,1,1}: 15 pairs, 6 tied -> sqrt(9/15)
    assert mm.max_attainable_tau([0, 0, 0, 1, 1, 1]) == pytest.approx(np.sqrt(9 / 15))
    assert mm.max_attainable_tau(np.arange(10.0)) == pytest.approx(1.0)
    assert mm.max_attainable_tau(np.ones(10)) == pytest.approx(0.0)


def test_max_attainable_tau_is_a_true_upper_bound():
    rng = np.random.default_rng(21)
    f = rng.integers(0, 3, size=60).astype(float)
    cap = mm.max_attainable_tau(f)
    # even a score that is f itself with random tie-breaking cannot exceed the cap
    best = max(mm.kendall_tau(f + 1e-6 * rng.random(60), f)[0] for _ in range(50))
    assert best <= cap + 1e-9
    # and the construction x = f + tiny tie-breaker approaches it closely
    assert best == pytest.approx(cap, abs=0.02)


def test_fault_resolution_summary():
    r = mm.fault_resolution([0.0, 0.0, 1.0, 1.0])
    assert r["distinct_values"] == 2.0 and r["n_suites"] == 4.0
    assert r["max_attainable_tau"] == pytest.approx(np.sqrt((6 - 2) / 6))


def test_fix_location_overlap():
    covered = {"b1": {"a.c:10", "a.c:11"}, "b2": {"x.c:1"}, "b3": set()}
    fixes = {"b1": ["a.c:11"], "b2": ["y.c:9"], "b3": ["z.c:3"], "b4": []}
    # b4 has no fix location and is ignored: 1 of 3 overlaps
    assert mm.fix_location_overlap(covered, fixes) == pytest.approx(1 / 3)
    assert mm.fix_location_overlap({}, {}) == 0.0


def test_normalized_effectiveness():
    assert mm.normalized_effectiveness(8, 10) == pytest.approx(0.8)
    assert mm.normalized_effectiveness(5, 0) == 0.0


def test_registry_now_includes_new_meta_metrics_and_stays_finite():
    for name in ("logistic_gain", "point_biserial", "rank_biserial", "incremental_r2"):
        assert name in mm.META_METRICS
    rng = np.random.default_rng(22)
    out = mm.evaluate_all(rng.random(60), (rng.random(60) < 0.4).astype(float), np.repeat([25, 50], 30))
    assert set(out) == set(mm.META_METRICS)
    assert all(np.isfinite(v) for v in out.values())
