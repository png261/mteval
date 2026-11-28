"""
Local cache management for MTEval datasets.
"""

import logging
import os
import re
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)

_SUBJECT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")

def validate_subject_id(subject_id: str) -> str:
    """Return the lower-cased id, or raise ValueError if it could escape the cache (paths, '..')."""
    sid = str(subject_id).lower()
    if not _SUBJECT_ID_RE.match(sid) or ".." in sid:
        raise ValueError(f"Invalid subject id {subject_id!r}: use letters, digits, '.', '_' or '-'")
    return sid

def get_cache_dir(create: bool = True) -> Path:
    """Return the base local cache directory for mteval datasets (created unless create=False)."""
    env_dir = os.environ.get("MTEVAL_DATA_DIR")
    if env_dir:
        path = Path(env_dir)
    else:
        path = Path.home() / ".cache" / "mteval"
    if create:
        path.mkdir(parents=True, exist_ok=True)
    return path

def get_subjects_dir() -> Path:
    """Return the subfolder where individual subjects are stored (created)."""
    s_dir = get_cache_dir() / "subjects"
    s_dir.mkdir(parents=True, exist_ok=True)
    return s_dir

def _is_valid_subject_dir(path: Path) -> bool:
    """A subject directory is usable once it holds config.json or subject_meta.json."""
    return path.is_dir() and ((path / "config.json").exists() or (path / "subject_meta.json").exists())

def _workspace_dir() -> Optional[Path]:
    """
    Return the repo's mteval_dataset/ build folder, or None outside a source checkout.
    Only a checkout (or editable install) has pyproject.toml beside the package;
    for a regular install the parent is site-packages and there is no workspace.
    """
    repo_root = Path(__file__).resolve().parent.parent.parent
    if not (repo_root / "pyproject.toml").exists():
        return None
    return repo_root / "mteval_dataset"

def _cache_roots() -> List[Path]:
    """Folders inside the cache that may hold <subject_id>/ directories."""
    cache = get_cache_dir(create=False)  # lookups must not create directories
    return [cache / "subjects", cache / "datasets", cache]

def _search_roots() -> List[Path]:
    """
    All folders that may hold <subject_id>/ directories, in lookup order.
    An explicit MTEVAL_DATA_DIR wins over the repo workspace; without it,
    a source checkout prefers its locally built mteval_dataset/.
    """
    ws = _workspace_dir()
    ws_roots = [ws / "subjects", ws] if ws else []
    if os.environ.get("MTEVAL_DATA_DIR"):
        return _cache_roots() + ws_roots
    return ws_roots + _cache_roots()

def get_download_dir(subject_id: str) -> Path:
    """Return where a downloaded subject is written: always inside the cache, never the repo workspace.
    (Does not create anything; the downloader creates it.)"""
    return get_cache_dir(create=False) / "subjects" / validate_subject_id(subject_id)

def get_subject_dir(subject_id: str) -> Path:
    """
    Return the directory to read a subject from.
    Picks the first location (see _search_roots) holding a complete subject, so an
    empty or half-built folder never hides a valid copy elsewhere. Falls back to an
    existing cache folder, then to the download location.
    """
    sid = validate_subject_id(subject_id)
    for root in _search_roots():
        candidate = root / sid
        if _is_valid_subject_dir(candidate):
            logger.debug("Subject '%s' resolved to %s", sid, candidate)
            return candidate

    for root in _cache_roots():
        if (root / sid).exists():
            return root / sid

    return get_download_dir(sid)

def is_subject_cached(subject_id: str) -> bool:
    """Check if a complete copy of a subject's dataset is available locally."""
    return _is_valid_subject_dir(get_subject_dir(subject_id))

def list_cached_subjects() -> List[str]:
    """List all subjects available locally, in the same locations get_subject_dir searches."""
    found = set()
    for root in _search_roots():
        if not root.is_dir():
            continue
        for p in root.iterdir():
            if p.name not in ("subjects", "datasets") and _is_valid_subject_dir(p):
                found.add(p.name)
    return sorted(found)
