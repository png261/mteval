"""Shared console and subject-path resolution for the CLI commands."""

from pathlib import Path
from typing import Optional
from rich.console import Console
from mteval.data_loader.cache import get_subject_dir


def resolve_target(target: str) -> Optional[Path]:
    """A local directory, or a subject id from the cache/workspace; None if neither exists."""
    path = Path(target)
    if path.is_dir():
        return path
    try:
        cand = get_subject_dir(target)
    except ValueError:  # not a valid subject id (e.g. a path that does not exist)
        return None
    return cand if cand.exists() else None


console = Console()
