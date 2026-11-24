"""Regression tests for the paper-fidelity fixes (Cao 2013, Liu 2014, Ba 2025, legacy parity)."""
import json

import numpy as np
import pytest

import mteval.metrics._arms as arms
from mteval.metrics import get_metric
from mteval.metrics import fault_detection as fd
from mteval.mutation.oracles import make_numeric_close
from mteval.telemetry.gcovr_adapter import build_telemetry


@pytest.fixture(autouse=True)
def _fresh_warnings():
    arms._warned.clear()  # _warn_once is once-per-process; reset so pytest.warns is order-independent


def _paired(src, fol):
    return {"lines": np.stack([np.asarray(src), np.asarray(fol)], axis=1)}


# ----------------------------------------------------- Cao, Zhou & Chen (QSIC 2013)
def test_cao_distances_follow_paper_definitions():
    # pair 0: src covers {0}, fol covers {1}            -> CMD 2
    # pair 1: src covers 0..9, fol covers 0..6           -> CMD 3 (paper: farther than pair 0)
    src = np.array([[1, 0] + [0] * 8, [1] * 10])
    fol = np.array([[0, 1] + [0] * 8, [1] * 7 + [0] * 3])
    t = _paired(src, fol)
    cmd = get_metric("SCMD")
    assert cmd.compute(np.array([0]), t) == 2.0
    assert cmd.compute(np.array([1]), t) == 3.0
    assert cmd.compute(np.array([0, 1]), t) == 2.5  # mean over the suite's pairs


def test_fmd_and_fhd_on_counts():
    t = _paired(np.array([[1, 100, 5]]), np.array([[3, 200, 5]]))
    assert get_metric("SFMD").compute(np.array([0]), t) == 2 + 100
    assert get_metric("SFHD").compute(np.array([0]), t) == 2


def test_branch_variants_need_branch_data():
    t = _paired(np.array([[1, 0]]), np.array([[0, 1]]))
    with pytest.warns(RuntimeWarning):
        assert np.isnan(get_metric("BCMD").compute(np.array([0]), t))
    t["branches"] = t["lines"]
    assert get_metric("BCMD").compute(np.array([0]), t) == 2.0


# ------------------------------------------------------------ numeric oracle
def test_numeric_close_handles_inf_and_nan():
    o = make_numeric_close()
    assert not o("inf", "5")
    assert not o("inf", "-inf")
    assert o("inf", "inf")
    assert o("nan", "nan")
    assert not o("nan", "1")
    assert o("1.0000000001", "1.0")
    assert not o("1", "2")


# ------------------------------------------------- Liu et al. (TSE 2014): crashes count
def test_mr_fdr_counts_crashes_as_detection():
    tel = {
        "kill_matrix": np.zeros((10, 1), bool),
        "crash_matrix": np.zeros((10, 1), bool),
        "mr_ids": np.array(["r"]),
    }
    tel["crash_matrix"][0, 0] = True
    assert get_metric("MR_FDR").compute(np.array([0]), tel) == pytest.approx(0.1)
    assert get_metric("MR_FDR_mr").compute(np.array([0]), tel) == 0.0


# ------------------------------------------- Metamorphic Coverage artifact: throw branches
def test_gcovr_keeps_throw_branches_by_default(tmp_path):
    def report(name, counts):
        doc = {"files": [{"file": "a.cc", "lines": [{"line_number": 1, "count": 1, "branches": [
            {"count": counts[0], "blockno": 0, "branchno": 0, "throw": False},
            {"count": counts[1], "blockno": 0, "branchno": 1, "throw": True}]}], "functions": []}]}
        p = tmp_path / name
        p.write_text(json.dumps(doc))
        return str(p)
    pairs = [{"mr_id": "MR1", "source": report("s.json", [1, 1]), "followup": report("f.json", [1, 0])}]
    assert build_telemetry(pairs)["branches"].shape[-1] == 2
    assert build_telemetry(pairs, exclude_throw=True)["branches"].shape[-1] == 1
    assert get_metric("MC_branch").compute(np.array([0]), build_telemetry(pairs)) == 0.5


# ----------------------------------------- legacy datasets: C_branch / C_func not NaN
def test_branch_and_func_fall_back_to_legacy_elements():
    rng = np.random.default_rng(0)
    elements = (rng.random((20, 2, 30)) < 0.2).astype(np.uint8)
    tel = {"elements": elements}
    suite = np.arange(8)
    sel = elements[suite]
    legacy_branch = (np.any(sel[:, 0] > 0, 0).sum() + np.any(sel[:, 1] > 0, 0).sum()) / 60
    legacy_func = np.mean(np.any(sel.reshape(8, -1) > 0, axis=0))
    with pytest.warns(RuntimeWarning):
        assert get_metric("C_branch").compute(suite, tel) == pytest.approx(legacy_branch)
    assert get_metric("C_func").compute(suite, tel) == pytest.approx(legacy_func)
    # real branch data takes precedence over the fallback
    tel["branches"] = np.ones((20, 2, 4), np.uint8)
    assert get_metric("C_branch").compute(suite, tel) == 1.0
