"""
Local cache management for MTEval datasets.
"""

import os
from pathlib import Path
from typing import List

def get_cache_dir() -> Path:
    """Return the base local cache directory for mteval datasets."""
    env_dir = os.environ.get("MTEVAL_DATA_DIR")
    if env_dir:
        path = Path(env_dir)
    else:
        path = Path.home() / ".cache" / "mteval"
    path.mkdir(parents=True, exist_ok=True)
    return path

def get_subjects_dir() -> Path:
    """Return the subfolder where individual subjects are stored."""
    s_dir = get_cache_dir() / "subjects"
    s_dir.mkdir(parents=True, exist_ok=True)
    return s_dir

def get_subject_dir(subject_id: str) -> Path:
    """
    Return the directory path for a specific subject inside cache.
    Checks subjects/<id>, then datasets/<id>, then <id>.
    """
    sid = subject_id.lower()
    candidate1 = get_subjects_dir() / sid
    if candidate1.exists():
        return candidate1

    candidate2 = get_cache_dir() / "datasets" / sid
    if candidate2.exists():
        return candidate2

    candidate3 = get_cache_dir() / sid
    if candidate3.exists():
        return candidate3

    # Default location for new downloads:
    return candidate1

def is_subject_cached(subject_id: str) -> bool:
    """Check if a subject's dataset is already downloaded and cached."""
    s_dir = get_subject_dir(subject_id)
    if not s_dir.exists():
        return False
    # Valid if config.json or subject_meta.json exists
    return (s_dir / "config.json").exists() or (s_dir / "subject_meta.json").exists()

def list_cached_subjects() -> List[str]:
    """List all subjects currently available in local cache."""
    found = set()
    
    # Check subjects/
    sub_dir = get_cache_dir() / "subjects"
    if sub_dir.exists():
        for p in sub_dir.iterdir():
            if p.is_dir() and ((p / "config.json").exists() or (p / "subject_meta.json").exists()):
                found.add(p.name)

    # Check datasets/
    ds_dir = get_cache_dir() / "datasets"
    if ds_dir.exists():
        for p in ds_dir.iterdir():
            if p.is_dir() and ((p / "config.json").exists() or (p / "subject_meta.json").exists()):
                found.add(p.name)

    # Check root cache
    for p in get_cache_dir().iterdir():
        if p.is_dir() and p.name not in ["subjects", "datasets"] and ((p / "config.json").exists() or (p / "subject_meta.json").exists()):
            found.add(p.name)

    return sorted(list(found))
