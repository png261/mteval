import numpy as np
import pytest

from mteval.meta_metrics.base import META_METRICS
from mteval.meta_metrics.decision.fault_revelation import revelation_lift
from mteval.meta_metrics.size_control.stratified_kendall import stratified_kendall
from mteval.metrics.diversity.text_div import levenshtein_distance


def test_revelation_lift_per_fault():
    scores = np.arange(10.0)                    # suite 9 is the metric's top 10%
    revealed = np.zeros((10, 2), bool)
    revealed[9, 0] = True                       # fault 0: only the top suite reveals it
    revealed[:5, 1] = True                      # fault 1: only low-scoring suites reveal it
    # fault 0: 1.0 - 0.1 = 0.9 ; fault 1: 0.0 - 0.5 = -0.5 ; mean 0.2
    assert revelation_lift(scores, revealed, 0.10) == pytest.approx(0.2)


def test_revelation_lift_is_nan_for_constant_scores_or_no_revealed_fault():
    assert np.isnan(revelation_lift(np.ones(5), np.ones(5, bool)))
    assert np.isnan(revelation_lift(np.arange(5.0), np.zeros(5, bool)))


def test_stratified_kendall_removes_the_control():
    rng = np.random.default_rng(0)
    control = rng.random(400)
    faults = control + rng.random(400)                    # control explains only part of the faults
    assert abs(stratified_kendall(control, faults, control)) < 0.15   # re-expressing the control adds nothing
    assert abs(stratified_kendall(control, faults, rng.random(400))) > 0.3  # unstratified signal stays
    extra = rng.random(400); faults2 = control + extra    # metric carrying independent signal
    assert stratified_kendall(extra, faults2, control) > 0.3


def test_registered_and_levenshtein():
    assert {"fault_revelation_lift", "adequacy_stratified_kendall"} <= set(META_METRICS)
    assert levenshtein_distance("abc", "abc") == 0.0 and levenshtein_distance("abc", "xyz") == 1.0
    assert levenshtein_distance("", "") == 0.0
