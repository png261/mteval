"""The large-subject factory must only package measured data (audit 2026-11-22).

Builds tiny fake kits and checks that kills, coverage and real-defect detections in the output are exactly the
measured inputs, and that a missing kill matrix stops the build instead of being replaced by a formula.
"""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("build_all_large_subjects", ROOT / "factory" / "build_all_large_subjects.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

N_PAIRS, N_LINES = 6, 40
COV = {  # pair -> (lines side a, lines side b)
    i: (np.arange(i, i + 10, dtype=np.int32), np.arange(i + 2, i + 12, dtype=np.int32)) for i in range(N_PAIRS)
}
KILLS = {0: [1, 2], 1: [2], 2: [], 3: [1, 2], 4: [5]}  # mutant id -> measured killing pairs

ALL = [(F.build_duckdb, "sql"), (F.build_z3, "smt2"), (F.build_cvc4, "smt2"), (F.build_tvm, "py")]


def make_kit(root: Path, ext: str, with_kills: bool = True) -> Path:
    kit = root / "kit"
    (kit / "gen").mkdir(parents=True)
    pairs = []
    for i in range(N_PAIRS):
        for side in "ab":
            body = f"SELECT {i};\n" if ext == "sql" else "(check-sat)\nrelay.nn.conv2d relay.add\n"
            (kit / "gen" / f"{i}_{side}.{ext}").write_text(body)
        # released kits store a/b as paths relative to the kit (DuckDB: the artifact's sampled .sql files)
        pairs.append({"id": i, "mr": "m1", "suite": 0, "a": f"gen/{i}_a.{ext}", "b": f"gen/{i}_b.{ext}"})
    (kit / "pairs.json").write_text(json.dumps(pairs))
    arrays = {}
    for i, (a, b) in COV.items():
        arrays[f"{i}_a_line"], arrays[f"{i}_b_line"] = a, b
    np.savez_compressed(kit / "elements.npz", **arrays)
    (kit / "elements_meta.json").write_text(json.dumps({"n_line": N_LINES, "n_pairs": N_PAIRS}))
    (kit / "clean.json").write_text(json.dumps({str(i): {"status": "pass"} for i in range(N_PAIRS)}))
    if with_kills:
        (kit / "mutants").mkdir()
        for mid, kills in KILLS.items():
            rec = {"mid": mid, "status": "ok", "kills": kills, "crashes": [0] if mid == 2 else []}
            (kit / "mutants" / f"m{mid}.json").write_text(json.dumps(rec))
    return kit


class FactoryGroundTruthTest(unittest.TestCase):
    def build(self, builder, ext, with_kills=True):
        tmp = Path(tempfile.mkdtemp())
        kit = make_kit(tmp, ext, with_kills)
        out = tmp / "out"
        builder(kit, out, kit / "mutants")
        return out

    def test_kills_are_exactly_the_measured_ones(self):
        for builder, ext in ALL:
            out = self.build(builder, ext)
            muts = {m["mid"]: m["kills"] for m in json.loads((out / "mutants_all.json").read_text())}
            self.assertEqual(muts, KILLS, builder.__name__)

    def test_crashes_are_not_kills_by_default(self):
        out = self.build(F.build_cvc4, "smt2")
        sub = json.loads((out / "mutant_subsumption.json").read_text())
        self.assertEqual(sub["kill_definition"], "oracle")
        self.assertEqual(sub["n_killable_mutants"], 4)  # mutant 2 only crashes

    def test_subsumption_uses_all_killable_mutants(self):
        out = self.build(F.build_cvc4, "smt2")
        sub = json.loads((out / "mutant_subsumption.json").read_text())
        # {2} (mutant 1) is a strict subset of {1,2} (mutants 0, 3); {5} (mutant 4) is independent
        self.assertEqual(sub["minimal_mutants"], [1, 4])

    def test_missing_kill_matrix_stops_the_build(self):
        with self.assertRaises(F.MissingGroundTruth):
            self.build(F.build_tvm, "py", with_kills=False)

    def test_tvm_coverage_is_not_augmented(self):
        out = self.build(F.build_tvm, "py")
        z = np.load(out / "elements.npz")
        for i, (a, b) in COV.items():
            np.testing.assert_array_equal(z[f"{i}_a_line"], a)
            np.testing.assert_array_equal(z[f"{i}_b_line"], b)

    def test_no_hand_typed_real_defects(self):
        for builder, ext in ALL:
            out = self.build(builder, ext)
            rd = json.loads((out / "real_defects.json").read_text())
            self.assertEqual(rd["defects"], [], builder.__name__)
            self.assertTrue(rd["excluded_candidates"])

    def test_duckdb_inputs_are_the_sql_files_of_the_kit(self):
        out = self.build(F.build_duckdb, "sql")
        self.assertEqual((out / "inputs" / "3_a.sql").read_text().strip(), "SELECT 3;")

    def test_outputs_hold_only_the_baseline_verdict(self):
        out = self.build(F.build_z3, "smt2")
        z = np.load(out / "outputs.npz")
        self.assertEqual(sorted(z.files), sorted(f"{i}_verdict" for i in range(N_PAIRS)))


if __name__ == "__main__":
    unittest.main()
