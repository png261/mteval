"""Seeded random baseline, C_size, MTcov_suite, strict MS_mt_rel and per-fault binary-outcome correlations."""

import numpy as np
import pytest

import mteval.meta_metrics as mm
from mteval.metrics import get_metric


# ------------------------------------------------------------------ C_random / C_size
def test_random_baseline_is_reproducible_seeded_and_uninformative():
    rng = np.random.default_rng(0)
    suites = [rng.choice(200, 25, replace=False) for _ in range(300)]
    tel = {"random_seed": 42}
    r = np.array([get_metric("C_random").compute(s, tel) for s in suites])
    assert np.all((r >= 0) & (r < 1))
    assert np.array_equal(r, [get_metric("C_random").compute(s[::-1], tel) for s in suites])  # order-free
    other = np.array([get_metric("C_random").compute(s, {"random_seed": 1337}) for s in suites])
    assert not np.array_equal(r, other)                                   # seed matters
    assert len(np.unique(r)) == len(r)                                    # not constant at fixed k
    gt = rng.random(300)
    assert abs(mm.kendall_tau(r, gt)[0]) < 0.12                           # ~0 association


def test_c_size_is_the_old_k_over_n():
    tel = {"lines": np.zeros((8, 2, 3))}
    assert get_metric("C_size").compute(np.array([0, 1]), tel) == pytest.approx(0.25)


# ------------------------------------------------------------------ MTcov_suite
def test_mtcov_suite_ignores_mrs_absent_from_the_suite():
    lines = np.zeros((3, 2, 4))
    lines[0, 0, [0, 1]] = 1          # MR x: 0.5
    lines[1, 1, :] = 1               # MR y: 1.0
    tel = {"lines": lines, "mr_ids": np.array(["x", "y", "z"])}
    assert get_metric("MTcov").compute(np.array([0, 1]), tel) == 0.0                  # pool variant: z missing
    assert get_metric("MTcov_suite").compute(np.array([0, 1]), tel) == pytest.approx(np.sqrt(0.5))
    assert get_metric("MTcov_suite").compute(np.array([1]), tel) == pytest.approx(1.0)
    assert np.isnan(get_metric("MTcov_suite").compute(np.array([], dtype=int), tel))


# ------------------------------------------------------------------ strict MS_mt_rel
def test_ms_mt_rel_strict_drops_crash_kills_from_numerator_and_denominator():
    kill = np.array([[1, 0, 0],      # m0: genuine kill by p0
                     [0, 1, 0],      # m1: only "killed" by a crashing cell -> not strictly killable
                     [0, 0, 1],      # m2: genuine kill by p2
                     [1, 0, 0]], bool)  # m3: invalid mutant
    crash = np.array([[0, 0, 0], [0, 1, 0], [0, 0, 0], [0, 0, 0]], bool)
    tel = {"kill_matrix": kill, "crash_matrix": crash, "mutant_valid": np.array([1, 1, 1, 0], bool)}
    ms = get_metric("MS_mt_rel_strict")
    assert ms.compute(np.array([0]), tel) == pytest.approx(0.5)          # 1 of {m0, m2}
    assert ms.compute(np.array([0, 1, 2]), tel) == pytest.approx(1.0)
    assert ms.compute(np.array([1]), tel) == 0.0
    assert get_metric("MS_mt_rel").compute(np.array([0]), tel) == pytest.approx(1 / 3)  # non-strict differs
    tel["kill_matrix_strict"] = kill & ~crash                             # precomputed key gives the same
    assert ms.compute(np.array([0]), tel) == pytest.approx(0.5)
    assert np.isnan(ms.compute(np.array([0]), {}))


# ------------------------------------------------------------------ per-fault binary outcome
def test_suite_fault_matrix():
    det = np.array([[1, 0, 0], [0, 0, 1]], bool)       # fault 0 found by p0, fault 1 by p2
    m = mm.suite_fault_matrix(det, [[0], [1], [1, 2], []])
    assert m.tolist() == [[True, False], [False, False], [False, True], [False, False]]


def test_per_fault_correlation_excludes_constant_faults_and_matches_pearson():
    rng = np.random.default_rng(5)
    s = rng.random(40)
    f_good = s > 0.5                                  # perfectly separated by the score
    f_all = np.ones(40, bool)                         # every suite detects -> excluded
    f_none = np.zeros(40, bool)                       # no suite detects -> excluded
    d = np.column_stack([f_good, f_all, f_none])
    res = mm.per_fault_correlation(s, d, "point_biserial")
    assert res["n_used"] == 1 and res["n_faults"] == 3
    assert res["mean"] == pytest.approx(np.corrcoef(s, f_good)[0, 1])
    assert np.isnan(res["values"][1]) and np.isnan(res["values"][2])
    assert mm.per_fault_rank_biserial(s, d) == pytest.approx(1.0)
    assert np.isnan(mm.per_fault_point_biserial(s, d[:, 1:]))        # nothing usable -> NaN, not 0
    with pytest.raises(ValueError):
        mm.per_fault_correlation(s, d, "spearman")
