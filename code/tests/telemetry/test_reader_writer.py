import json
import numpy as np
import pytest
from mteval.metrics import get_metric
from dataset_fixtures import write_dataset


def test_reader_exposes_lines_hits_branches_functions(tmp_path):
    from mteval.telemetry.reader import load_telemetry
    tel = load_telemetry(write_dataset(tmp_path / "s"))
    assert {"elements", "lines", "branches", "functions"} <= set(tel)
    assert tel["lines"].shape == (3, 2, 10) and tel["branches"].shape == (3, 2, 6)
    row = tel["lines"][0]
    assert row[0, 1] == 5 and row[1, 4] == 9 and row[0, 0] == 0   # hit counts, not 0/1
    assert tel["elements"][0][0, 1] == 1                           # legacy key stays binary
    assert tel["branches"][np.array([0])].tolist()[0][0][:3] == [1, 1, 0]
    suite = np.array([0])
    assert get_metric("C_branch").compute(suite, tel) == pytest.approx(3 / 6)   # true branch coverage
    assert get_metric("BCMD").compute(suite, tel) == 2.0                         # arms differ on 0 and 2
    assert get_metric("SFMD").compute(suite, tel) == 5 + 0 + 1 + 9               # uses the counts
    assert get_metric("C_func").compute(suite, tel) == pytest.approx(2 / 4)
    with pytest.raises(IndexError):
        tel["lines"][3]


def test_reader_raw_counts_feed_cao_frequency_distances(tmp_path):
    from mteval.telemetry.reader import load_telemetry
    tel = load_telemetry(write_dataset(tmp_path / "s", counts=True))
    assert tel["count_resolution"] == {"lines": "exact", "branches": "exact"}
    assert tel["line_counts"][0][1].tolist()[:5] == [0, 0, 1, 3, 700]
    assert tel["branch_counts"][0][0].tolist()[:3] == [2, 5, 0]
    suite = np.array([0])
    # pair 0, lines 1..4: a = 40, 1, 6, 0; b = 0, 1, 3, 700
    assert get_metric("SFMD").compute(suite, tel) == 40 + 0 + 3 + 700
    assert get_metric("SFHD").compute(suite, tel) == 3
    # branches 0..2: a = 2, 5, 0; b = 0, 7, 1
    assert get_metric("BCMD").compute(suite, tel) == 2.0
    assert get_metric("BFMD").compute(suite, tel) == 2 + 2 + 1
    assert get_metric("BFHD").compute(suite, tel) == 3.0
    # Ba et al.'s hit-count MC keeps reading 'lines' (floor(log2) hits): lines 1, 3, 4 differ out of 10
    assert get_metric("C_hit_diff").compute(suite, tel) == pytest.approx(3 / 10)


def test_reader_without_counts_warns_that_branch_frequency_equals_bcmd(tmp_path):
    from mteval.metrics._common import _warned
    from mteval.telemetry.reader import load_telemetry
    tel = load_telemetry(write_dataset(tmp_path / "s"))
    assert tel["count_resolution"] == {"lines": "log2", "branches": "binary"} and "branch_counts" not in tel
    _warned.clear()
    suite = np.array([0])
    with pytest.warns(RuntimeWarning, match="equal BCMD"):
        bfmd = get_metric("BFMD").compute(suite, tel)
    assert bfmd == get_metric("BCMD").compute(suite, tel) == 2.0


def test_reader_out_of_range_ids_warn_and_missing_meta_is_inferred(tmp_path):
    from mteval.telemetry.reader import load_telemetry
    tel = load_telemetry(write_dataset(tmp_path / "s", n_line=3))
    with pytest.warns(RuntimeWarning, match="outside"):
        tel["lines"][0]
    d = write_dataset(tmp_path / "t")
    (d / "elements_meta.json").write_text(json.dumps({"n_pairs": 3}))
    with pytest.warns(RuntimeWarning, match="inferred"):
        tel = load_telemetry(d)
    assert tel["lines"].shape[2] == 5        # max line id 4 + 1, not a silent 1000


def test_reader_picks_distance_and_spectra_by_name(tmp_path):
    from mteval.telemetry.reader import load_telemetry
    np.savez(tmp_path / "distances.npz", input_dist=np.ones((2, 2)), coverage_jaccard=np.zeros((2, 2)))
    np.savez(tmp_path / "sbfl_spectra.npz", realbug_spectra=np.ones((3, 4)))
    tel = load_telemetry(tmp_path)
    assert tel["distances"].sum() == 0 and tel["spectra"].shape == (3, 4)


def test_writer_and_reader_use_the_same_schema(tmp_path):
    from mteval.telemetry.writer import save_all_telemetry
    from mteval.telemetry.reader import load_telemetry
    save_all_telemetry(tmp_path, np.ones((2, 2, 3)), distances=np.eye(2), spectra=np.ones((3, 4)))
    tel = load_telemetry(tmp_path)
    assert tel["distances"].shape == (2, 2) and tel["spectra"].shape == (3, 4)
    with np.load(tmp_path / "distances.npz") as d:
        assert "coverage_jaccard" in d
