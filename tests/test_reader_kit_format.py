"""The telemetry reader must use everything an mc-validity kit stores: lines, hit buckets, branches, functions."""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from mteval.exceptions import TelemetryCorruptedError
from mteval.metrics.base import get_metric
from mteval.telemetry.reader import load_telemetry


def write_kit(d: Path, with_n_line: bool = True) -> None:
    # pair 0: same lines, different hit buckets on line 2 (log2 buckets 0 vs 3)
    # pair 1: line 1500 (>= 1000) on side a only
    arrays = {
        "0_a_line": np.array([1, 2], dtype=np.int32), "0_a_hits": np.array([0, 0], dtype=np.int8),
        "0_b_line": np.array([1, 2], dtype=np.int32), "0_b_hits": np.array([0, 3], dtype=np.int8),
        "1_a_line": np.array([1, 1500], dtype=np.int32), "1_a_hits": np.array([0, 1], dtype=np.int8),
        "1_b_line": np.array([1], dtype=np.int32), "1_b_hits": np.array([0], dtype=np.int8),
        "0_a_branch": np.array([0], dtype=np.int32), "0_b_branch": np.array([1], dtype=np.int32),
        "1_a_branch": np.array([], dtype=np.int32), "1_b_branch": np.array([2], dtype=np.int32),
        "0_a_func": np.array([0], dtype=np.int32), "0_b_func": np.array([0], dtype=np.int32),
        "1_a_func": np.array([0], dtype=np.int32), "1_b_func": np.array([0], dtype=np.int32),
    }
    np.savez_compressed(d / "elements.npz", **arrays)
    meta = {"n_pairs": 2, "n_branch": 4, "n_func": 2}
    if with_n_line:
        meta["n_line"] = 2000
    (d / "elements_meta.json").write_text(json.dumps(meta))


class ReaderKitFormatTest(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        write_kit(self.d)
        self.t = load_telemetry(self.d)

    def test_line_ids_above_1000_are_kept(self):
        self.assertGreater(self.t["elements"][1][0, 1500], 0)

    def test_executed_once_is_still_covered(self):
        # bucket floor(log2(1)) = 0 must not read as "not covered"
        self.assertGreater(self.t["elements"][0][0, 1], 0)

    def test_hit_buckets_make_mc_hit_differ_from_mc_line(self):
        suite = np.array([0])
        self.assertEqual(get_metric("C_diff").compute(suite, self.t), 0.0)
        self.assertGreater(get_metric("C_hit_diff").compute(suite, self.t), 0.0)

    def test_branch_and_function_coverage_use_their_own_data(self):
        suite = np.array([0, 1])
        self.assertAlmostEqual(get_metric("C_branch").compute(suite, self.t), 3 / 4)
        self.assertAlmostEqual(get_metric("C_func").compute(suite, self.t), 1 / 2)

    def test_no_branch_data_gives_nan(self):
        t = {"elements": self.t["elements"]}
        self.assertTrue(np.isnan(get_metric("C_branch").compute(np.array([0]), t)))

    def test_missing_n_line_is_an_error(self):
        d = Path(tempfile.mkdtemp())
        write_kit(d, with_n_line=False)
        with self.assertRaises(TelemetryCorruptedError):
            load_telemetry(d)


if __name__ == "__main__":
    unittest.main()
