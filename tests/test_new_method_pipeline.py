"""experiments/test_new_method.py must use measured kills only and never invent statistics (audit 2026-11-22)."""

import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

import mteval

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("test_new_method", ROOT / "experiments" / "test_new_method.py")
TNM = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TNM)

N_PAIRS, N_LINES = 150, 400


def make_subject(root: Path, name: str, seed: int, with_kills: bool = True) -> Path:
    """Random coverage; mutant on line L is killed by the pairs whose two sides differ on L (an MC-like world)."""
    rng = np.random.default_rng(seed)
    d = root / name
    d.mkdir(parents=True)
    arrays, a_cov, b_cov = {}, [], []
    for i in range(N_PAIRS):
        a = np.flatnonzero(rng.random(N_LINES) < 0.02).astype(np.int32)
        b = np.flatnonzero(rng.random(N_LINES) < 0.02).astype(np.int32)
        arrays[f"{i}_a_line"], arrays[f"{i}_b_line"] = a, b
        a_cov.append(set(a.tolist()))
        b_cov.append(set(b.tolist()))
    np.savez_compressed(d / "elements.npz", **arrays)
    (d / "elements_meta.json").write_text(json.dumps({"n_line": N_LINES, "n_pairs": N_PAIRS}))
    (d / "pairs.json").write_text(json.dumps([{"id": i, "mr": "m"} for i in range(N_PAIRS)]))
    clean = {str(i): {"status": "pass" if i % 10 else "fail"} for i in range(N_PAIRS)}
    (d / "clean.json").write_text(json.dumps(clean))
    mutants = []
    for mid, line in enumerate(rng.choice(N_LINES, size=40)):
        m = {"mid": mid, "status": "ok", "line": int(line)}
        if with_kills:
            diff = [i for i in range(N_PAIRS) if (line in a_cov[i]) != (line in b_cov[i])]
            m["kills"] = [i for i in diff if rng.random() < 0.15]
        mutants.append(m)
    (d / "mutants_all.json").write_text(json.dumps(mutants))
    return d


class NewMethodPipelineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def run_eval(self, d, metrics, sizes=(20,), suites=60):
        return TNM.evaluate_subject(mteval.Subject(str(d)), metrics, list(sizes), suites, 1, "oracle")

    def test_refuses_subject_without_measured_kills(self):
        d = make_subject(self.tmp, "nokill", 1, with_kills=False)
        with self.assertRaises(TNM.NoMeasuredKills), redirect_stdout(io.StringIO()):
            self.run_eval(d, ["C_diff"])

    def test_constant_metric_is_reported_not_jittered(self):
        d = make_subject(self.tmp, "s", 2)
        with redirect_stdout(io.StringIO()):
            res = self.run_eval(d, ["C_random", "C_diff"])
        self.assertTrue(res[("C_random", 20)]["constant"])  # k/N is constant at fixed k
        self.assertFalse(res[("C_diff", 20)]["constant"])

    def test_only_baseline_pass_pairs_are_sampled(self):
        d = make_subject(self.tmp, "s", 3)
        pool = TNM.baseline_pass_pairs(mteval.Subject(str(d)), N_PAIRS)
        self.assertTrue(all(i % 10 for i in pool))
        self.assertEqual(len(pool), N_PAIRS - N_PAIRS // 10)

    def test_statistics_are_computed(self):
        dirs = [make_subject(self.tmp, f"s{i}", 10 + i) for i in range(3)]
        out = io.StringIO()
        with redirect_stdout(out):
            rc = TNM.main(sum([["--subject-dir", str(d)] for d in dirs], [])
                          + ["--metrics", "C_diff,C_stmt", "--sizes", "20", "--suites", "60"])
        self.assertEqual(rc, 0)
        text = out.getvalue()
        for typed in ("750.2", "5200.1", "94.5%", "99.2%"):
            self.assertNotIn(typed, text)
        self.assertIn("DerSimonian-Laird", text)


if __name__ == "__main__":
    unittest.main()
