import unittest
import json
import tempfile
import shutil
from pathlib import Path
from mteval.dataset.template import validate_subject_dataset, REQUIRED_SUBJECT_FILES, REQUIRED_SUBJECT_DIRS

class TestDatasetTemplate(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.sub_dir = Path(self.test_dir) / "test_subject"
        self.sub_dir.mkdir()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_template_missing_files(self):
        is_valid, errors = validate_subject_dataset(self.sub_dir)
        self.assertFalse(is_valid)
        self.assertGreater(len(errors), 0)
        self.assertTrue(any("subject_meta.json" in e for e in errors))

    def test_template_full_mock(self):
        import numpy as np
        (self.sub_dir / "inputs").mkdir()
        (self.sub_dir / "source").mkdir()
        (self.sub_dir / "source" / "dummy.c").write_text("int main(){return 0;}")
        
        # Required files
        meta = {
            "schema_version": "mteval-v1.2-deep-telemetry",
            "subject_id": "MOCK",
            "name": "Mock Subject",
            "language": "C",
            "domain": "test",
            "n_covered_lines": 100,
            "n_branches": 50,
            "n_funcs": 10,
            "n_mrs": 1,
            "mrs": ["mr1"],
            "n_pairs": 1,
            "n_mutants_total": 5,
            "n_mutants_killable": 2,
            "n_minimal_mutants": 1,
            "n_realbugs": 1,
            "telemetry_features": ["test"]
        }
        (self.sub_dir / "subject_meta.json").write_text(json.dumps(meta))
        (self.sub_dir / "mr_spec.json").write_text(json.dumps({"mr1": {}}))
        
        (self.sub_dir / "inputs" / "0_a.txt").write_text("input a")
        (self.sub_dir / "inputs" / "0_b.txt").write_text("input b")
        
        pairs = [{
            "id": 0, "mr": "mr1", "suite": 1, "name": "p0",
            "input_a": "inputs/0_a.txt", "input_b": "inputs/0_b.txt"
        }]
        (self.sub_dir / "pairs.json").write_text(json.dumps(pairs))
        (self.sub_dir / "pairs.jsonl").write_text(json.dumps(pairs[0]) + "\n")
        
        (self.sub_dir / "elements_meta.json").write_text(json.dumps({"n_line": 100, "n_branch": 50, "n_func": 10}))
        np.savez_compressed(self.sub_dir / "elements.npz", **{"0_a_line": np.array([1, 2])})
        np.savez_compressed(self.sub_dir / "outputs.npz", **{"0_a": np.array([1.0, 0.0])})
        (self.sub_dir / "clean.json").write_text(json.dumps({"0": {"status": "pass"}}))
        
        dist = np.zeros((1, 1), dtype=np.float32)
        np.savez_compressed(self.sub_dir / "distances.npz", coverage_jaccard=dist, input_dist=dist)
        
        (self.sub_dir / "mutants_all.json").write_text("[]")
        (self.sub_dir / "mutant_subsumption.json").write_text("{}")
        
        rdef = {
            "subject_id": "MOCK",
            "defects": [{
                "defect_id": "MOCK-001",
                "status": "verified_full",
                "has_real_fix": True,
                "pattern": "m_inv",
                "source_urls": ["https://example.com"]
            }]
        }
        (self.sub_dir / "real_defects.json").write_text(json.dumps(rdef))
        (self.sub_dir / "realbugs.json").write_text(json.dumps(rdef))
        
        np.savez_compressed(self.sub_dir / "sbfl_spectra.npz", realbug_spectra=np.zeros((10, 4)), lines=np.arange(10))
        (self.sub_dir / "suites.jsonl").write_text('{"suite_id": "k25", "size": 25, "pair_indices": [0]}\n')
        (self.sub_dir / "MANIFEST.sha256").write_text("dummyhash  subject_meta.json\n")
        
        is_valid, errors = validate_subject_dataset(self.sub_dir)
        self.assertTrue(is_valid, f"Validation failed with errors: {errors}")

if __name__ == "__main__":
    unittest.main()


# ------------------------------------------------------------- template / audit
def test_template_can_verify_manifest_hashes(tmp_path):
    from mteval.dataset.template import validate_subject_dataset
    ok, errors = validate_subject_dataset(tmp_path, verify_hashes=True)
    assert not ok and any("Missing required" in e for e in errors)


def test_published_v1_layout_validates_and_detects_tampering(tmp_path):
    from dataset_fixtures import make_package
    from mteval.dataset.template import validate_subject_dataset
    pkg = make_package(tmp_path / "toy")
    assert validate_subject_dataset(pkg, verify_hashes=True) == (True, [])
    (pkg / "clean.json").write_text("{}")
    ok, errors = validate_subject_dataset(pkg, verify_hashes=True)
    assert not ok and any("MANIFEST.sha256" in e for e in errors)
    (pkg / "mutants_all.json").unlink()
    assert any("mutants_all.json" in e for e in validate_subject_dataset(pkg)[1])
