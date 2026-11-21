import unittest
import json
from pathlib import Path

class TestDefect4MRScientificQuality(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_dir = Path(__file__).resolve().parent.parent
        cls.master_file = cls.base_dir / "mteval" / "data_loader" / "REAL_DEFECTS_49_MASTER.json"
        cls.catalog_file = cls.base_dir / "mteval" / "data_loader" / "catalog.json"
        
        with open(cls.master_file, "r", encoding="utf-8") as f:
            cls.master_data = json.load(f)
            
        with open(cls.catalog_file, "r", encoding="utf-8") as f:
            cls.catalog_data = json.load(f)

    def test_total_defect_count(self):
        """Verify census of exactly 49 real scientific defects."""
        defects = self.master_data.get("defects", [])
        self.assertEqual(len(defects), 49, f"Expected 49 real defects, found {len(defects)}")
        self.assertEqual(self.master_data.get("total_real_defects"), 49)

    def test_two_tier_verification_status(self):
        """Verify two-tier verification: 34 verified_full, 15 candidate_full."""
        defects = self.master_data.get("defects", [])
        verified = [d for d in defects if d.get("status") == "verified_full"]
        candidates = [d for d in defects if d.get("status") == "candidate_full"]
        
        self.assertEqual(len(verified), 34, f"Expected 34 verified_full defects, got {len(verified)}")
        self.assertEqual(len(candidates), 15, f"Expected 15 candidate_full defects, got {len(candidates)}")
        self.assertEqual(len(verified) + len(candidates), 49)

    def test_five_noether_patterns_coverage(self):
        """Verify representation of all 5 Noether meta-patterns."""
        expected_patterns = {"m_inv", "m_mono", "m_conv", "m_adj", "m_rev"}
        found_patterns = {d.get("pattern") for d in self.master_data.get("defects", [])}
        
        self.assertEqual(expected_patterns, found_patterns, f"Missing patterns: {expected_patterns - found_patterns}")
        
        # Verify counts per pattern
        pattern_counts = {}
        for d in self.master_data.get("defects", []):
            p = d.get("pattern")
            pattern_counts[p] = pattern_counts.get(p, 0) + 1
            
        for p in expected_patterns:
            self.assertGreater(pattern_counts[p], 0, f"Pattern {p} has 0 defects")

    def test_upstream_source_url_integrity(self):
        """Verify all 49 defects link to genuine upstream repositories."""
        defects = self.master_data.get("defects", [])
        for d in defects:
            did = d.get("defect_id")
            urls = d.get("source_urls", [])
            self.assertGreater(len(urls), 0, f"Defect {did} has no source URLs")
            for u in urls:
                self.assertTrue(u.startswith("http://") or u.startswith("https://"), f"Invalid URL scheme in {did}: {u}")
                self.assertNotIn("localhost", u)
                self.assertNotIn("example.com", u)
                self.assertNotIn("{fix_hash}", u)

    def test_two_arm_revisions_structure(self):
        """Verify two-arm discrimination: buggy vs fixed states defined."""
        defects = self.master_data.get("defects", [])
        for d in defects:
            did = d.get("defect_id")
            revs = d.get("revisions", {})
            self.assertIn("buggy", revs, f"Defect {did} missing buggy revision")
            self.assertIn("fixed", revs, f"Defect {did} missing fixed revision")
            self.assertTrue(bool(revs["buggy"]), f"Defect {did} has empty buggy revision")
            self.assertTrue(bool(revs["fixed"]), f"Defect {did} has empty fixed revision")

    def test_catalog_synchronization(self):
        """Verify all 49 defects are registered in mteval catalog.json."""
        defects = self.master_data.get("defects", [])
        subjects = self.catalog_data.get("subjects", {})
        
        # In catalog.json, subjects include large systems (5) + Defect4MR (49)
        self.assertGreaterEqual(len(subjects), 54)
        
        for d in defects:
            did_key = d.get("defect_id").lower()
            self.assertIn(did_key, subjects, f"Defect {did_key} not registered in catalog.json")
            cat_entry = subjects[did_key]
            self.assertIn(cat_entry.get("tier"), ["scientific", "defect4mr"])
            self.assertEqual(cat_entry.get("meta_pattern"), d.get("pattern"))
            self.assertEqual(cat_entry.get("status"), d.get("status"))

    def test_empirical_scientific_diversity(self):
        """Verify coverage across 7 major scientific families (A through G)."""
        defects = self.master_data.get("defects", [])
        families = {d.get("family") for d in defects}
        expected_families = {"Family A", "Family B", "Family C", "Family D", "Family E", "Family F", "Family G"}
        
        # At least 6 of the 7 scientific families represented
        common = families.intersection(expected_families)
        self.assertGreaterEqual(len(common), 6, f"Too few scientific families: {common}")
