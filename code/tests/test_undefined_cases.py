"""Undefined cases return NaN (never a free 0.0)."""

import math

import numpy as np

from mteval.meta_metrics import evaluate_all, top_k_precision
from mteval.metrics import get_metric


def test_mutation_scores_are_nan_without_valid_mutants():
    tele = {"kill_matrix": np.zeros((2, 3), bool), "mutant_valid": np.zeros(2, bool)}
    assert math.isnan(get_metric("MS_mt").compute(np.array([0, 1]), tele))
    assert math.isnan(get_metric("MS_mt_rel").compute(np.array([0, 1]), {"kill_matrix": np.zeros((2, 3), bool)}))


def test_mr_div_is_nan_without_mutation_data_and_zero_for_one_mr():
    assert math.isnan(get_metric("MR_div").compute(np.array([0, 1]), {}))
    tele = {"kill_matrix": np.array([[1, 1], [0, 1]], bool), "mr_ids": np.array(["a", "a"])}
    assert get_metric("MR_div").compute(np.array([0, 1]), tele) == 0.0


def test_top_k_precision_is_nan_when_all_faults_tie():
    assert math.isnan(top_k_precision(np.arange(20.0), np.ones(20)))


def test_evaluate_all_can_report_the_tau_cap():
    rng = np.random.default_rng(1)
    s, f = rng.random(30), np.round(rng.random(30), 1)
    assert "max_attainable_tau" not in evaluate_all(s, f)
    assert 0 < evaluate_all(s, f, include_bound=True)["max_attainable_tau"] <= 1


def test_c_common_equals_c_pair():
    rng = np.random.default_rng(3)
    tele = {"lines": (rng.random((10, 2, 30)) < 0.5).astype(int)}
    suite = np.arange(10)
    assert get_metric("C_common").compute(suite, tele) == get_metric("C_pair").compute(suite, tele)
