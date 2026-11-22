"""
Unit tests for Catalog registry and atomic package management.
"""

import unittest
from pathlib import Path
from mteval.data_loader.catalog import Catalog
from mteval.data_loader.cache import get_subject_dir, is_subject_cached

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
        self.assertEqual(sqlite_meta["tarball"], "sqlite.tar.gz")

if __name__ == "__main__":
    unittest.main()
