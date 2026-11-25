"""
Unit tests for Catalog registry and atomic package management.
"""

import unittest
from pathlib import Path
from mteval.data_loader.catalog import Catalog
from mteval.data_loader.cache import get_subject_dir, is_subject_cached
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
