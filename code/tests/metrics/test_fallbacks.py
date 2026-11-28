import numpy as np
import pytest
from mteval.metrics import get_metric


# ---------------------------------------------------------- metric robustness
def test_d_dist_fallback_matches_old_formula_without_n2e_memory():
    rng = np.random.default_rng(0)
    el = (rng.random((12, 2, 40)) < 0.3).astype(np.uint8)
    suite = np.array([1, 4, 5, 9, 11])
    sel = el[suite].reshape(len(suite), -1).astype(float)
    dm = np.linalg.norm(sel[:, None, :] - sel[None, :, :], axis=-1)
    old = np.mean(dm[~np.eye(len(suite), dtype=bool)]) / (np.max(dm) + 1e-9)
    assert get_metric("D_dist").compute(suite, {"elements": el}) == pytest.approx(old)


def test_single_arm_2d_data_is_not_split_into_fake_arms():
    # (N, E) without pair_layout is single-arm: a paired metric is undefined, not "1.0 by column split"
    t = {"elements": np.array([[1, 1, 0, 0], [0, 0, 1, 1]], np.uint8)}
    for name in ("C_diff", "C_pair", "C_gain", "C_common", "C_hit_diff", "C_diff_entropy", "C_sub", "A_comp"):
        assert np.isnan(get_metric(name).compute(np.array([0, 1]), t)), name


def test_paired_metrics_read_lines_and_report_missing_data_as_nan():
    lines = np.random.default_rng(0).integers(0, 3, (5, 2, 6))
    suite = np.arange(5)
    assert get_metric("C_diff").compute(suite, {"lines": lines}) == get_metric("C_diff").compute(suite, {"elements": lines})
    assert np.isnan(get_metric("C_diff").compute(suite, {}))
    assert np.isnan(get_metric("D_info").compute(suite, {}))


def test_two_dimensional_fallbacks_are_consistent_and_empty_suites_work():
    el = np.array([[1, 1, 0, 1, 0, 0]], np.uint8)       # (1, 2E): src = [1,1,0], fol = [1,0,0]
    t = {"elements": el, "pair_layout": "concat"}
    s = np.array([0])
    assert get_metric("C_diff").compute(s, t) == pytest.approx(1 / 3)
    assert get_metric("C_pair").compute(s, t) == pytest.approx(1 / 3)       # was plain coverage 0.5
    assert get_metric("C_diff_entropy").compute(s, t) <= 1.0
    empty = np.array([], int)
    for name in ("C_diff", "C_pair", "C_gain", "C_common", "C_hit_diff", "D_info", "D_exec", "C_diff_entropy", "C_sub"):
        assert get_metric(name).compute(empty, t) == 0.0
