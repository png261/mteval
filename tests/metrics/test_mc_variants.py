import numpy as np
import pytest

from mteval.metrics import get_metric


def _tel():
    lines = np.zeros((3, 2, 4))
    lines[0, 0, [0, 1]] = 1; lines[0, 1, [0]] = 1          # pair 0 (MR x): xor = {1}
    lines[1, 0, [2]] = 1; lines[1, 1, [3]] = 1             # pair 1 (MR y): xor = {2, 3}
    lines[2, 0, [0]] = 1; lines[2, 1, [0, 3]] = 1          # pair 2 (MR y): xor = {3}
    return {"lines": lines, "mr_ids": np.array(["x", "y", "y"])}


def test_mc_permr_averages_mc_over_the_suites_mrs():
    tel = _tel()
    assert get_metric("MC_perMR").compute(np.array([0, 1, 2]), tel) == pytest.approx((1 / 4 + 2 / 4) / 2)
    # one MR only: same as MC_line
    assert get_metric("MC_perMR").compute(np.array([1, 2]), tel) == pytest.approx(get_metric("MC_line").compute(np.array([1, 2]), tel))


def test_mc_pairmean_is_the_mean_pair_xor_share():
    assert get_metric("MC_pairmean").compute(np.array([0, 1, 2]), _tel()) == pytest.approx((1 + 2 + 1) / 3 / 4)


def test_variants_return_nan_without_line_data():
    for name in ("MC_perMR", "MC_pairmean"):
        assert np.isnan(get_metric(name).compute(np.array([0]), {"mr_ids": np.array(["x"])}))
