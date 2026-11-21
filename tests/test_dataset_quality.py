import unittest
import os
import json
import tempfile
import shutil
import numpy as np
from pathlib import Path
from mteval.data_loader.quality import audit_dataset, CertificationReport

class TestDatasetQualityAudit(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.sub_dir = Path(self.test_dir) / "test_subject"
        self.sub_dir.mkdir()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_audit_fails_on_empty(self):
        report = audit_dataset(self.sub_dir, live_exec_test=False)
        self.assertFalse(report.passed)
        self.assertEqual(report.certified_level, "REJECTED")
        self.assertGreater(report.failed_checks, 0)

    def test_audit_passes_on_complete_mock(self):
        (self.sub_dir / "inputs").mkdir()
        (self.sub_dir / "source").mkdir()
        (self.sub_dir / "source" / "code.c").write_text("int f(){return 0;}")

        meta = {
            "schema_version": "mteval-v1.2-deep-telemetry",
            "subject_id": "TEST_SUB",
            "name": "Test Subject",
            "language": "C",
            "domain": "Unit Test",
            "n_covered_lines": 50,
            "n_branches": 20,
            "n_funcs": 5,
            "n_mrs": 1,
            "mrs": ["mr1"],
            "n_pairs": 2,
            "n_mutants_total": 2,
            "n_mutants_killable": 1,
            "n_minimal_mutants": 1,
            "n_realbugs": 1,
            "telemetry_features": ["full_raw_outputs_npz"]
        }
        (self.sub_dir / "subject_meta.json").write_text(json.dumps(meta))
        (self.sub_dir / "mr_spec.json").write_text(json.dumps({"mr1": {"name": "MR 1"}}))

        (self.sub_dir / "inputs" / "0_a.txt").write_text("SELECT 1;")
        (self.sub_dir / "inputs" / "0_b.txt").write_text("SELECT 1;")
        (self.sub_dir / "inputs" / "1_a.txt").write_text("SELECT 2;")
        (self.sub_dir / "inputs" / "1_b.txt").write_text("SELECT 2;")

        pairs = [
            {"id": 0, "mr": "mr1", "suite": 1, "name": "p0", "input_a": "inputs/0_a.txt", "input_b": "inputs/0_b.txt"},
            {"id": 1, "mr": "mr1", "suite": 1, "name": "p1", "input_a": "inputs/1_a.txt", "input_b": "inputs/1_b.txt"}
        ]
        (self.sub_dir / "pairs.json").write_text(json.dumps(pairs))
        (self.sub_dir / "pairs.jsonl").write_text("\n".join(json.dumps(p) for p in pairs) + "\n")

        (self.sub_dir / "elements_meta.json").write_text(json.dumps({"n_line": 50, "n_branch": 20, "n_func": 5}))
        np.savez_compressed(self.sub_dir / "elements.npz", **{
            "0_a_line": np.array([1, 2, 3]), "0_b_line": np.array([1, 2]),
            "1_a_line": np.array([2, 3, 4]), "1_b_line": np.array([3, 4])
        })
        np.savez_compressed(self.sub_dir / "outputs.npz", **{
            "0_a": np.array([1.0, 100.0]), "0_b": np.array([1.0, 100.0]),
            "1_a": np.array([1.0, 200.0]), "1_b": np.array([1.0, 200.0])
        })
        (self.sub_dir / "clean.json").write_text(json.dumps({"0": {"status": "pass"}, "1": {"status": "pass"}}))

        # 2x2 distance matrix
        dist_mat = np.array([[0.0, 0.5], [0.5, 0.0]], dtype=np.float32)
        np.savez_compressed(self.sub_dir / "distances.npz", coverage_jaccard=dist_mat, input_dist=dist_mat, output_dist=dist_mat)

        # Mutants
        mutants = [
            {"mid": 0, "file": "code.c", "line": 10, "col": 5, "op": "test", "kills": [0], "crashes": []},
            {"mid": 1, "file": "code.c", "line": 20, "col": 5, "op": "test", "kills": [], "crashes": []}
        ]
        (self.sub_dir / "mutants_all.json").write_text(json.dumps(mutants))
        (self.sub_dir / "mutant_subsumption.json").write_text(json.dumps({"minimal_mutants": [0]}))

        # Real defects
        rdef = {
            "total_real_defects": 1,
            "defects": [{
                "defect_id": "TEST-001",
                "status": "verified_full",
                "has_real_fix": True,
                "fix_commit": "abcdef123456",
                "source_urls": ["https://github.com/example/repo/commit/abcdef123456"],
                "revisions": {"buggy": "abcdef123456^", "fixed": "abcdef123456"},
                "pattern": "m_inv"
            }]
        }
        (self.sub_dir / "real_defects.json").write_text(json.dumps(rdef))
        (self.sub_dir / "realbugs.json").write_text(json.dumps(rdef))

        # Spectra: 50 lines, 4 cols. N_pass=1 (pair 1), N_fail=1 (pair 0)
        spectra = np.zeros((50, 4), dtype=np.int64)
        spectra[:, 0] = 1 # e_p
        spectra[:, 2] = 0 # n_p (e_p + n_p = 1)
        spectra[:, 1] = 1 # e_f
        spectra[:, 3] = 0 # n_f (e_f + n_f = 1)
        np.savez_compressed(self.sub_dir / "sbfl_spectra.npz", realbug_spectra=spectra, lines=np.arange(50))

        # Suites
        suites = []
        for k in [25, 50, 100]:
            for i in range(40):
                suites.append({"suite_id": f"k{k}_s{i}", "size": k, "pair_indices": [0, 1]})
        (self.sub_dir / "suites.jsonl").write_text("\n".join(json.dumps(s) for s in suites) + "\n")

        # Manifest
        import hashlib
        lines = []
        for root, dirs, files in os.walk(self.sub_dir):
            for fname in sorted(files):
                if fname == "MANIFEST.sha256":
                    continue
                fp = Path(root) / fname
                rel = fp.relative_to(self.sub_dir)
                h = hashlib.sha256(fp.read_bytes()).hexdigest()
                lines.append(f"{h}  {rel}")
        (self.sub_dir / "MANIFEST.sha256").write_text("\n".join(lines) + "\n")

        report = audit_dataset(self.sub_dir, live_exec_test=False)
        self.assertTrue(report.passed, f"Failed checks: {[r for r in report.results if not r.passed]}")
        self.assertEqual(report.certified_level, "CERTIFIED_GOLD")
        self.assertTrue((self.sub_dir / "CERTIFICATE.json").exists())

if __name__ == "__main__":
    unittest.main()
