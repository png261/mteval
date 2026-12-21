"""
Unit tests for mteval.meta_metrics.

Expected values are worked out by hand on tiny inputs, not copied from the code's output.
"""

import numpy as np
import pytest

from mteval import meta_metrics as mm
from mteval.inference.holm import holm_adjusted_pvalues


# ----------------------------------------------------------------- association
def test_perfect_monotone_relation():
    x = np.arange(20, dtype=float)
    y = x ** 3  # monotone but not linear
    assert mm.kendall_tau(x, y)[0] == pytest.approx(1.0)
    assert mm.spearman_rho(x, y)[0] == pytest.approx(1.0)
    assert mm.pearson_r(x, y)[0] < 1.0  # linear measure sees the curvature
    assert mm.kendall_tau(x, -y)[0] == pytest.approx(-1.0)


def test_pearson_pvalue_is_real_not_constant():
    rng = np.random.default_rng(0)
    x = rng.normal(size=200)
    _, p_noise = mm.pearson_r(x, rng.normal(size=200))
    _, p_signal = mm.pearson_r(x, x + 0.1 * rng.normal(size=200))
    assert p_noise > 0.01
    assert p_signal < 1e-10


@pytest.mark.parametrize("fn", [mm.kendall_tau, mm.spearman_rho, mm.pearson_r])
def test_constant_input_is_neutral(fn):
    assert fn(np.ones(10), np.arange(10.0)) == (0.0, 1.0)
    assert fn(np.arange(10.0), np.ones(10)) == (0.0, 1.0)


def test_distance_correlation_sees_nonmonotone_dependence():
    x = np.linspace(-1, 1, 101)
    y = x ** 2  # Spearman ~ 0, but fully dependent
    assert abs(mm.spearman_rho(x, y)[0]) < 0.05
    assert mm.distance_correlation(x, y) > 0.4
    assert mm.mutual_information(x, y) > 0.5


def test_distance_correlation_identical_is_one():
    x = np.random.default_rng(1).normal(size=50)
    assert mm.distance_correlation(x, x) == pytest.approx(1.0, abs=1e-6)


def test_mutual_information_independent_is_small():
    rng = np.random.default_rng(2)
    x, y = rng.normal(size=5000), rng.normal(size=5000)
    assert mm.mutual_information(x, y) < 0.05


# ------------------------------------------------------------- size control
def test_size_confounder_is_removed():
    """Score and faults both just follow size -> raw tau high, controlled value ~ 0."""
    rng = np.random.default_rng(3)
    size = np.repeat([10, 20, 30, 40, 50], 40).astype(float)
    score = size + rng.normal(0, 3, size.shape)
    faults = size + rng.normal(0, 3, size.shape)
    assert mm.kendall_tau(score, faults)[0] > 0.6
    assert abs(mm.partial_spearman(score, faults, size)) < 0.2
    assert abs(mm.partial_kendall(score, faults, size)) < 0.2
    assert abs(mm.fixed_size_kendall(score, faults, size)) < 0.2


def test_fixed_size_keeps_real_signal():
    rng = np.random.default_rng(4)
    size = np.repeat([10.0, 20.0], 100)
    quality = rng.normal(size=200)
    score = quality + 0.1 * rng.normal(size=200)
    faults = quality + 0.1 * rng.normal(size=200)
    assert mm.fixed_size_kendall(score, faults, size) > 0.7
    assert mm.partial_spearman(score, faults, size) > 0.7


def test_fixed_size_skips_tiny_groups():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    assert mm.fixed_size_kendall(x, x, np.array([1, 1, 2, 2])) == 0.0  # groups < min_group


def test_partial_with_constant_size_equals_plain():
    x, y = np.arange(10.0), np.arange(10.0) ** 2
    assert mm.partial_spearman(x, y, np.ones(10)) == pytest.approx(1.0)


# ---------------------------------------------------------- decision / selection
def test_concordance_ratio_hand_computed():
    s = np.array([1.0, 2.0, 3.0])
    f = np.array([1.0, 3.0, 2.0])
    # strictly-better pairs (A,B): (2,1) f 3>=1 ok, (3,1) f 2>=1 ok, (3,2) f 2>=3 no -> 2/3
    assert mm.concordance_ratio(s, f) == pytest.approx(2 / 3)
    assert mm.concordance_ratio(np.ones(5), np.arange(5.0)) == 0.5
    # tied faults count half: an uninformative metric stays at chance level
    assert mm.concordance_ratio(np.arange(4.0), np.zeros(4)) == 0.5
    rng = np.random.default_rng(0)
    null = [mm.concordance_ratio(rng.random(60), rng.integers(0, 3, 60) / 2) for _ in range(200)]
    assert abs(np.mean(null) - 0.5) < 0.02


def test_kendall_by_size_reports_each_group():
    s = np.r_[np.arange(5.0), np.arange(5.0)]
    f = np.r_[np.arange(5.0), -np.arange(5.0)]
    z = np.r_[np.ones(5), 2 * np.ones(5)]
    assert mm.kendall_by_size(s, f, z) == {1.0: pytest.approx(1.0), 2.0: pytest.approx(-1.0)}
    assert mm.fixed_size_kendall(s, f, z) == pytest.approx(0.0)


def test_a12_hand_computed():
    s = np.array([1.0, 2.0, 3.0, 4.0])
    f = np.array([0.0, 0.0, 1.0, 1.0])
    assert mm.a12_median_split(s, f) == pytest.approx(1.0)
    assert mm.a12_median_split(s, f[::-1]) == pytest.approx(0.0)
    assert mm.a12_median_split(s, np.ones(4)) == pytest.approx(0.5)


def test_auc_hand_computed():
    f = np.array([0.0, 0.0, 1.0, 1.0])
    assert mm.auc_roc(np.array([1.0, 2.0, 3.0, 4.0]), f) == pytest.approx(1.0)
    assert mm.auc_roc(np.array([4.0, 3.0, 2.0, 1.0]), f) == pytest.approx(0.0)
    assert mm.auc_roc(np.ones(4), f) == pytest.approx(0.5)
    # one swap: pos {3,4} neg {1,2} with scores [1,3,2,4] -> pairs won 3 of 4
    assert mm.auc_roc(np.array([1.0, 3.0, 2.0, 4.0]), f) == pytest.approx(0.75)


def test_top_k_precision_and_tie_handling():
    n = 100
    s = np.arange(n, dtype=float)
    assert mm.top_k_precision(s, s) == pytest.approx(1.0)
    assert mm.top_k_precision(s, -s) == pytest.approx(0.0)
    # all scores tied: the metric picks "randomly" -> expected hit rate = 10/100
    assert mm.top_k_precision(np.ones(n), s) == pytest.approx(0.10)
    # result must not depend on suite order
    perm = np.random.default_rng(5).permutation(n)
    assert mm.top_k_precision(np.ones(n)[perm], s[perm]) == pytest.approx(0.10)


def test_selection_regret():
    f = np.array([0.1, 0.9, 0.5])
    assert mm.selection_regret(np.array([1.0, 3.0, 2.0]), f) == pytest.approx(0.0)
    assert mm.selection_regret(np.array([3.0, 1.0, 2.0]), f) == pytest.approx(0.8)
    # tie at the top between f=0.1 and f=0.9 -> expected pick 0.5 -> regret 0.4
    assert mm.selection_regret(np.array([3.0, 3.0, 1.0]), f) == pytest.approx(0.4)


# ------------------------------------------------------------------ diagnostics
def test_false_security_and_saturation():
    s = np.array([0.9, 0.95, 0.5, 0.85])
    f = np.array([0.0, 0.7, 0.0, 0.4])
    assert mm.false_security_rate(s, f, 0.8) == pytest.approx(1 / 3)
    # no suite reaches the threshold: undefined, not a free "perfect" 0.0
    assert np.isnan(mm.false_security_rate(np.array([0.1, 0.2]), np.array([0.0, 0.0]), 0.8))
    assert np.isnan(mm.saturation_rate(np.array([0.1, 0.2]), np.array([0.0, 0.0])))
    s2 = np.array([1.0, 1.0, 0.5])
    assert mm.saturation_rate(s2, np.array([1.0, 0.5, 0.2])) == pytest.approx(0.5)


def test_false_alarm_rate():
    s = np.array([1.0, 2.0, 3.0, 4.0])  # median 2.5 -> low = first two
    f = np.array([1.0, 0.2, 0.3, 1.0])
    assert mm.false_alarm_rate(s, f) == pytest.approx(0.5)
    assert np.isnan(mm.false_alarm_rate(s, np.zeros(4)))
    assert np.isnan(mm.false_alarm_rate(np.full(4, 0.3), f))  # constant scores: no below-median suites


def test_coefficient_of_variation():
    assert mm.coefficient_of_variation(np.array([2.0, 2.0])) == 0.0
    assert mm.coefficient_of_variation(np.array([1.0, 3.0])) == pytest.approx(np.sqrt(2) / 2)  # ddof=1
    # Ba et al. Table 4 -> Table 5 (MC, TVM): CV 0.31
    assert mm.coefficient_of_variation(np.array([3.27, 5.08])) == pytest.approx(0.31, abs=0.005)
    assert mm.coefficient_of_variation(np.array([4.0])) == 0.0
    assert mm.coefficient_of_variation(np.zeros(3)) == 0.0


# --------------------------------------------------------------------- comparison
def test_paired_delta_tau_detects_better_metric():
    rng = np.random.default_rng(6)
    q = rng.normal(size=150)
    faults = q + 0.2 * rng.normal(size=150)
    good = q + 0.2 * rng.normal(size=150)
    noise = rng.normal(size=150)
    delta, (lo, hi), p = mm.paired_delta_tau(good, noise, faults, n_boot=300)
    assert delta > 0.3 and lo > 0 and p < 0.05
    # same metric vs itself: zero difference
    d0, _, p0 = mm.paired_delta_tau(good, good, faults, n_boot=100)
    assert d0 == 0.0 and p0 == 1.0


def test_holm_adjusted_pvalues():
    adj = holm_adjusted_pvalues([0.01, 0.04, 0.03])
    # sorted: .01*3=.03, .03*2=.06, .04*1=.04 -> monotone .03,.06,.06
    assert adj == pytest.approx([0.03, 0.06, 0.06])
    # .8*2=1.6 -> capped at 1; .9*1=.9 but monotone running max keeps 1.0
    assert holm_adjusted_pvalues([0.9, 0.8]) == pytest.approx([1.0, 1.0])


# ----------------------------------------------------------------------- registry
def test_evaluate_all_with_and_without_sizes():
    rng = np.random.default_rng(7)
    s = rng.random(60)
    f = s + 0.1 * rng.random(60)
    sizes = np.repeat([25, 50], 30)
    full = mm.evaluate_all(s, f, sizes)
    no_size = mm.evaluate_all(s, f)
    assert set(full) == set(mm.META_METRICS)
    assert set(no_size) == {k for k, v in mm.META_METRICS.items() if not v.needs_sizes}
    assert all(np.isfinite(v) for v in full.values())
    assert full["kendall_tau"] > 0.5


def test_evaluate_all_rejects_length_mismatch():
    with pytest.raises(ValueError):
        mm.evaluate_all(np.ones(3), np.ones(4))


def test_all_meta_metrics_survive_constant_scores():
    out = mm.evaluate_all(np.full(40, 0.3), np.random.default_rng(8).random(40), np.repeat([1, 2], 20))
    # no crash; metrics undefined for constant scores report NaN instead of a fake best value
    undefined = {"false_alarm_rate", "false_security_rate", "saturation_rate",
                 "fault_revelation_lift", "adequacy_stratified_kendall"}
    assert out and all(np.isfinite(v) or n in undefined for n, v in out.items())


# ------------------------------------------------------------ incremental R2 (regression view)
def test_incremental_r2_zero_for_pure_size_proxy():
    rng = np.random.default_rng(10)
    size = np.repeat([10.0, 20.0, 30.0, 40.0], 50)
    quality = rng.normal(size=size.shape)
    faults = 0.1 * size + 2.0 * quality  # size and hidden quality both matter
    proxy = size + rng.normal(0, 1, size.shape)  # tracks size only
    real = quality + 0.3 * rng.normal(size=size.shape)  # tracks the hidden quality
    assert mm.incremental_r2(proxy, faults, size) < 0.03
    assert mm.incremental_r2(real, faults, size) > 0.3
    # the raw correlation of the proxy looks respectable, which is exactly the trap
    assert mm.kendall_tau(proxy, faults)[0] > 0.2


def test_incremental_r2_bounds_and_degenerate():
    rng = np.random.default_rng(11)
    s, f, z = rng.random(50), rng.random(50), np.repeat([1.0, 2.0], 25)
    assert 0.0 <= mm.incremental_r2(s, f, z) <= 1.0
    assert mm.incremental_r2(np.ones(50), f, z) == 0.0
    # constant size: reduces to plain R2 of rank regression (= spearman^2 for one predictor)
    rho = mm.spearman_rho(s, f)[0]
    assert mm.incremental_r2(s, f, np.ones(50)) == pytest.approx(rho ** 2, abs=1e-9)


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


def test_suite_normalized_effectiveness_counts_covered_mutants_from_lines():
    lines = np.zeros((3, 2, 4), int)
    lines[0, 0, 0] = lines[0, 1, 1] = 1        # pair 0 runs lines 0 (source) and 1 (follow-up)
    lines[1, 0, 2] = 1                         # pair 1: line 2
    lines[2, 0, 3] = 1                         # pair 2: line 3
    kill = np.zeros((4, 3), bool)
    kill[0, 0] = kill[1, 2] = kill[2, 2] = kill[3, 1] = True
    tele = {"lines": lines, "kill_matrix": kill, "mutant_line": np.array([0, 2, 3, -1])}
    # suite {0, 1}: lines 0-2 run -> m0, m1 covered; m3 (no line) is killed, so counted; kills m0, m3 -> 2 / 3
    assert mm.suite_normalized_effectiveness([0, 1], tele) == pytest.approx(2 / 3)
    # suite {2}: line 3 -> m2 covered; m1 killed -> counted; both killed -> 1
    assert mm.suite_normalized_effectiveness([2], tele) == pytest.approx(1.0)
    # only m0 and m2 count
    assert mm.suite_normalized_effectiveness([0, 1], tele, mutant_mask=[True, False, True, False]) == pytest.approx(1.0)
    assert np.isnan(mm.suite_normalized_effectiveness([0], {"lines": lines, "kill_matrix": kill}))


def test_registry_now_includes_new_meta_metrics_and_stays_finite():
    for name in ("logistic_gain", "point_biserial", "rank_biserial", "incremental_r2"):
        assert name in mm.META_METRICS
    rng = np.random.default_rng(22)
    out = mm.evaluate_all(rng.random(60), (rng.random(60) < 0.4).astype(float), np.repeat([25, 50], 30))
    assert set(out) == set(mm.META_METRICS)
    # saturation_rate is undefined (NaN) when no suite reaches the 0.99 threshold
    assert all(np.isfinite(v) for n, v in out.items() if n != "saturation_rate")


# ------------------------------------------------------------ audit regressions
def test_non_finite_input_is_rejected_not_scored_as_best():
    f = np.array([0.1, 0.5, 0.2, 0.4])
    with pytest.raises(ValueError):
        mm.selection_regret(np.array([np.nan, 1.0, 2.0, 3.0]), f)
    with pytest.raises(ValueError):
        mm.kendall_tau(np.array([np.nan, 1.0, 2.0, 3.0]), f)


def test_logistic_gain_is_nan_not_perfect_when_score_is_collinear_with_size():
    rng = np.random.default_rng(3)
    size = np.repeat([10.0, 20.0, 30.0, 40.0], 25)
    faults = (rng.random(100) < 0.5).astype(float)
    g = mm.logistic_gain(size.copy(), faults, size)  # score == size: singular design
    assert np.isnan(g) or g < 0.05                    # was 0.668 (a failed fit counted as a perfect one)


def test_paired_delta_tau_pvalue_is_never_exactly_zero():
    rng = np.random.default_rng(1)
    faults = rng.random(60)
    good = faults + 0.05 * rng.normal(size=60)
    bad = rng.random(60)
    _, _, p = mm.paired_delta_tau(good, bad, faults, n_boot=200)
    assert p > 0.0
