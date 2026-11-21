"""
Local cache management for MTEval datasets.
"""

import os
from pathlib import Path
from typing import List

def get_cache_dir() -> Path:
    """Return the base local cache directory for datasets."""
    env_dir = os.environ.get("MTEVAL_DATA_DIR")
    if env_dir:
        path = Path(env_dir)
    else:
        path = Path.home() / ".cache" / "mteval" / "datasets"
    path.mkdir(parents=True, exist_ok=True)
    return path

def get_subject_dir(subject_id: str) -> Path:
    """Return the directory path for a specific subject inside cache."""
    return get_cache_dir() / subject_id.lower()

def is_subject_cached(subject_id: str) -> bool:
    """Check if a subject's dataset is already downloaded and cached."""
    s_dir = get_subject_dir(subject_id)
    return s_dir.exists() and (s_dir / "config.json").exists()

def list_cached_subjects() -> List[str]:
    """List all subjects currently available in local cache."""
    cache = get_cache_dir()
    subjects = []
    for p in cache.iterdir():
        if p.is_dir() and (p / "config.json").exists():
            subjects.append(p.name)
    return sorted(subjects)
