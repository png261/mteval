import importlib.util
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location("controls", Path(__file__).resolve().parents[1] / "experiments" / "run_dataset_controls.py")
controls = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(controls)


def test_within_tau_ignores_differences_between_groups():
    # score and truth both rise with the group, but are unrelated inside each group
    rng = np.random.default_rng(0)
    strata = np.repeat([1, 2, 3], 40)
    truth = strata + rng.normal(0, 0.1, 120)
    score = strata + rng.normal(0, 0.1, 120)
    assert controls.tau_b(score, truth) > 0.5
    assert abs(controls.within_tau(score, truth, strata)) < 0.25


def test_within_tau_recovers_a_planted_signal():
    rng = np.random.default_rng(1)
    strata = np.repeat([1, 2], 40)
    truth = rng.random(80)
    assert controls.within_tau(truth + rng.normal(0, 0.05, 80), truth, strata) > 0.8


def test_permute_within_keeps_each_group_multiset():
    strata = np.repeat([1, 2], 5)
    y = np.arange(10, dtype=float)
    out = controls.permute_within(y, strata, np.random.default_rng(2))
    assert sorted(out[:5]) == sorted(y[:5]) and sorted(out[5:]) == sorted(y[5:])


def test_permutation_null_is_centred_and_a_random_score_is_not_significant():
    rng = np.random.default_rng(3)
    strata = np.repeat([1, 2], 40)
    x, y = rng.random(80), rng.random(80)
    obs, p, null_mean, null_sd = controls.perm_pvalue(lambda a, b: controls.within_tau(a, b, strata), x, y, strata, 300, rng, within=True)
    assert abs(null_mean) < 0.05 and null_sd > 0 and p > 0.01


def test_constant_inputs_give_nan_not_zero():
    assert np.isnan(controls.tau_b(np.ones(10), np.arange(10)))
    assert np.isnan(controls.within_tau(np.ones(20), np.arange(20.0), np.repeat([1, 2], 10)))
