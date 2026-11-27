"""
MTEval Benchmark Catalog and Registry.
Manages metadata, scale tiers, domains, and atomic package definitions for all subjects.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional

from mteval.data_loader.cache import get_cache_dir

logger = logging.getLogger(__name__)

DEFAULT_CATALOG_FILE = Path(__file__).resolve().parent.parent / "data" / "catalog.json"


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None
    except FileNotFoundError:
        return None
    except Exception as e:
        logger.warning("Ignoring unreadable catalog %s: %s", path, e)
        return None


class Catalog:
    """Manages benchmark subjects registry and query filters."""

    def __init__(self, catalog_dict: Optional[Dict[str, Any]] = None):
        self.data = catalog_dict if catalog_dict is not None else self._load_default()

    @classmethod
    def _load_default(cls) -> Dict[str, Any]:
        """
        Packaged catalog + user catalog from the cache. The packaged catalog is authoritative
        for the subjects it lists (so an old cached copy can never shadow updated hashes);
        the cache catalog only adds subjects the package does not know.
        """
        packaged = _read_json(DEFAULT_CATALOG_FILE)
        cached = _read_json(get_cache_dir(create=False) / "catalog.json")
        if packaged is None and cached is None:
            return {"version": "1.0.0", "subjects": {}}
        if packaged is None:
            return cached or {"version": "1.0.0", "subjects": {}}
        merged = dict(packaged)
        merged["subjects"] = dict(packaged.get("subjects", {}))
        for sid, meta in (cached or {}).get("subjects", {}).items():
            merged["subjects"].setdefault(sid, meta)
        return merged

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Catalog":
        """Load the merged default catalog, or exactly the catalog at ``path``."""
        if path is None:
            return cls()
        data = _read_json(Path(path))
        if data is None:
            raise FileNotFoundError(f"Catalog not found or unreadable: {path}")
        return cls(data)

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
            if tier and (entry.get("tier") or "").lower() != tier.lower():
                continue
            if domain and (entry.get("domain") or "").lower() != domain.lower():
                continue
            if language and (entry.get("language") or "").lower() != language.lower():
                continue
            results.append(entry)
        return results

    def add_or_update_subject(self, subject_id: str, metadata: Dict[str, Any]):
        """Register or update a subject in the catalog."""
        sid = subject_id.lower()
        if "subjects" not in self.data:
            self.data["subjects"] = {}
        self.data["subjects"][sid] = metadata
