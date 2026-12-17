"""
Unit tests for Catalog registry and atomic package management.
"""

import unittest
from mteval.data_loader.catalog import Catalog
import json

class TestCatalog(unittest.TestCase):
    def setUp(self):
        self.catalog = Catalog.load()

    def test_catalog_load(self):
        self.assertGreater(len(self.catalog.subjects), 0)
        self.assertIn("sqlite", self.catalog.subjects)
        self.assertIn("pocketfft", self.catalog.subjects)

    def test_filter_by_tier(self):
        large_subjects = self.catalog.filter_subjects(tier="large")
        ids = [s["id"] for s in large_subjects]
        self.assertIn("sqlite", ids)
        self.assertIn("duckdb", ids)
        self.assertNotIn("pocketfft", ids)

    def test_filter_by_domain(self):
        dbms_subjects = self.catalog.filter_subjects(domain="dbms")
        ids = [s["id"] for s in dbms_subjects]
        self.assertIn("sqlite", ids)
        self.assertIn("duckdb", ids)
        self.assertNotIn("z3", ids)

    def test_subject_metadata_fields(self):
        sqlite_meta = self.catalog.get_subject("sqlite")
        self.assertIsNotNone(sqlite_meta)
        self.assertEqual(sqlite_meta["tier"], "large")
        self.assertEqual(sqlite_meta["domain"], "dbms")
        self.assertIn("tarball", sqlite_meta)
        self.assertEqual(sqlite_meta["tarball"], "mteval_sqlite_v1.tar.gz")  # published v1-preview file name

if __name__ == "__main__":
    unittest.main()


def test_released_catalog_counts_match_summary():
    """Catalog counts of the published packages equal the per-subject table of the full_v1 run (DATASET_TODO_v2 item 2)."""
    from pathlib import Path
    summary = Path(__file__).resolve().parents[2] / "experiments" / "full_v1" / "results" / "SUMMARY.md"
    rows = {}
    for line in summary.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 12 and cells[2].isdigit():  # subject | MRs | pairs | valid | ... | faults | faults detectable
            rows[cells[0]] = cells
    subjects = Catalog.load().subjects
    released = {sid: s for sid, s in subjects.items() if s.get("availability") == "v1-preview"}
    assert set(released) == set(rows)
    for sid, s in released.items():
        r = rows[sid]
        assert (s["num_pairs"], s["num_mutants"], s["num_killed_mutants"]) == (int(r[2]), int(r[6]), int(r[8])), sid
        assert s["num_real_defects"] + s["num_seeded_faults"] == int(r[10]), sid  # 'faults' = seeded (SIR) or real (SQLite)
    assert {s.get("availability") for s in subjects.values()} <= {"v1-preview", "planned", "withdrawn"}
    assert subjects["cvc4"]["availability"] == "withdrawn"


# --------------------------------------------------------------------- catalog
def test_catalog_empty_dict_is_respected_and_packaged_wins(tmp_path, monkeypatch):
    from mteval.data_loader.catalog import Catalog
    assert Catalog({}).subjects == {}
    stale = {"version": "0", "subjects": {"sqlite": {"md5": "stale", "tier": "x"}, "mine": {"tier": "custom"}}}
    monkeypatch.setenv("MTEVAL_DATA_DIR", str(tmp_path))
    (tmp_path / "catalog.json").write_text(json.dumps(stale))
    cat = Catalog.load()
    assert cat.get_subject("sqlite")["md5"] != "stale"      # packaged data is authoritative
    assert cat.get_subject("mine") == {"tier": "custom"}    # user additions survive
    assert Catalog({"subjects": {"a": {"tier": None}}}).filter_subjects(tier="large") == []


def test_shipped_minimal_set_equals_the_one_subject_computes():
    """tools/publish/make_subsumption.py (DATASET_TODO_v2 item 6) keeps MS_mt_min unchanged: same rule as Subject."""
    import importlib.util
    from pathlib import Path
    import numpy as np
    from mteval.core.subject import minimal_mask_from_kills
    spec = importlib.util.spec_from_file_location("ms", Path(__file__).resolve().parents[2] / "tools" / "publish" / "make_subsumption.py")
    ms = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ms)
    rng = np.random.default_rng(0)
    for _ in range(50):
        kill = rng.random((12, 6)) < 0.3
        kill[3] = kill[1]                      # duplicate kill sets keep only the lowest row
        got = ms.minimal([(i, i, frozenset(np.flatnonzero(kill[i]).tolist())) for i in range(12)])
        assert set(got) == set(np.flatnonzero(minimal_mask_from_kills(kill, np.ones(12, bool))).tolist())
