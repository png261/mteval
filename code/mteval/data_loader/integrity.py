"""
Data integrity verification using cryptographic hashes (SHA-256, MD5).
"""

import hashlib
from pathlib import Path
from typing import Dict, Tuple

def _file_digest(file_path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with open(file_path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()

def compute_sha256(file_path: Path) -> str:
    """Compute the SHA-256 hex digest of a file in streaming chunks."""
    return _file_digest(file_path, "sha256")

def compute_md5(file_path: Path) -> str:
    """Compute the MD5 hex digest of a file (Zenodo publishes MD5 checksums)."""
    return _file_digest(file_path, "md5")

def read_manifest(manifest_path: Path) -> Dict[str, str]:
    """Parse a sha256sum-style manifest into {relative_path: expected_hash}."""
    entries: Dict[str, str] = {}
    with open(manifest_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(maxsplit=1)
            if len(parts) != 2:
                continue
            expected_hash, rel_path = parts
            entries[rel_path.lstrip("*")] = expected_hash.lower()  # '*' marks binary mode
    return entries

def verify_manifest(subject_dir: Path) -> Tuple[bool, Dict[str, str]]:
    """
    Verify all files listed in subject_dir/MANIFEST.sha256.
    Returns (is_valid, errors_dict). Entries pointing outside subject_dir are rejected.
    """
    subject_dir = Path(subject_dir)
    manifest_path = subject_dir / "MANIFEST.sha256"
    if not manifest_path.exists():
        return False, {"MANIFEST.sha256": "File missing"}

    root = subject_dir.resolve()
    errors: Dict[str, str] = {}
    for rel_path, expected_hash in read_manifest(manifest_path).items():
        target_file = (root / rel_path).resolve()
        if not target_file.is_relative_to(root):
            errors[rel_path] = "Path escapes the subject directory"
            continue
        if not target_file.is_file():
            errors[rel_path] = "Missing file"
            continue
        actual_hash = compute_sha256(target_file)
        if actual_hash != expected_hash:
            errors[rel_path] = f"Hash mismatch: expected {expected_hash}, got {actual_hash}"

    return len(errors) == 0, errors
