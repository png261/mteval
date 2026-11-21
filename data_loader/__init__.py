"""
Data loading and Zenodo integration package.
"""

from mteval.data_loader.cache import get_cache_dir, get_subject_dir, is_subject_cached, list_cached_subjects
from mteval.data_loader.integrity import compute_sha256, verify_manifest
from mteval.data_loader.zenodo import ZenodoClient

__all__ = [
    "get_cache_dir",
    "get_subject_dir",
    "is_subject_cached",
    "list_cached_subjects",
    "compute_sha256",
    "verify_manifest",
    "ZenodoClient",
]
