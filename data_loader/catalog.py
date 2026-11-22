"""
MTEval Benchmark Catalog and Registry.
Manages metadata, scale tiers, domains, and atomic package definitions for all subjects.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, List, Optional

from mteval.data_loader.cache import get_cache_dir

DEFAULT_CATALOG_FILE = Path(__file__).resolve().parent / "catalog.json"

class Catalog:
    """Manages benchmark subjects registry and query filters."""

    def __init__(self, catalog_dict: Optional[Dict[str, Any]] = None):
        self.data = catalog_dict or self._load_default()

    @classmethod
    def _load_default(cls) -> Dict[str, Any]:
        """Load catalog from local cache, package default, or empty."""
        cache_cat = get_cache_dir() / "catalog.json"
        if cache_cat.exists():
            try:
                with open(cache_cat, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        
        if DEFAULT_CATALOG_FILE.exists():
            try:
                with open(DEFAULT_CATALOG_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass

        return {"version": "1.0.0", "subjects": {}}

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Catalog":
        target = path or (get_cache_dir() / "catalog.json")
        if not target.exists():
            target = DEFAULT_CATALOG_FILE
        if target.exists():
            with open(target, "r", encoding="utf-8") as f:
                return cls(json.load(f))
        return cls()

    def save(self, path: Optional[Path] = None):
        target = path or (get_cache_dir() / "catalog.json")
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)

    @property
    def version(self) -> str:
        return self.data.get("version", "1.0.0")

    @property
    def subjects(self) -> Dict[str, Dict[str, Any]]:
        return self.data.get("subjects", {})

    def get_subject(self, subject_id: str) -> Optional[Dict[str, Any]]:
        """Look up a subject by its case-insensitive identifier."""
        sid = subject_id.lower()
        return self.subjects.get(sid)

    def filter_subjects(
        self,
        tier: Optional[str] = None,
        domain: Optional[str] = None,
        language: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Filter subjects by tier (large/medium/small/scientific), domain, or language."""
        results = []
        for sid, meta in self.subjects.items():
            entry = dict(meta)
            entry["id"] = sid
            if tier and entry.get("tier", "").lower() != tier.lower():
                continue
            if domain and entry.get("domain", "").lower() != domain.lower():
                continue
            if language and entry.get("language", "").lower() != language.lower():
                continue
            results.append(entry)
        return results

    def add_or_update_subject(self, subject_id: str, metadata: Dict[str, Any]):
        """Register or update a subject in the catalog."""
        sid = subject_id.lower()
        if "subjects" not in self.data:
            self.data["subjects"] = {}
        self.data["subjects"][sid] = metadata
