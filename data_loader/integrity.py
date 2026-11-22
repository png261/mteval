"""
Data integrity verification using cryptographic hashes (SHA-256).
"""

import hashlib
from pathlib import Path
from typing import Dict, Tuple

def compute_sha256(file_path: Path) -> str:
    """Compute the SHA-256 hex digest of a file in streaming chunks."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def verify_manifest(subject_dir: Path) -> Tuple[bool, Dict[str, str]]:
    """
    Verify all files in subject_dir against its MANIFEST.sha256.
    Returns (is_valid, errors_dict).
    """
    manifest_path = subject_dir / "MANIFEST.sha256"
    if not manifest_path.exists():
        return False, {"MANIFEST.sha256": "File missing"}

    errors = {}
    with open(manifest_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(maxsplit=1)
            if len(parts) != 2:
                continue
            expected_hash, rel_path = parts
            target_file = subject_dir / rel_path
            if not target_file.exists():
                errors[rel_path] = "Missing file"
                continue
            actual_hash = compute_sha256(target_file)
            if actual_hash != expected_hash:
                errors[rel_path] = f"Hash mismatch: expected {expected_hash}, got {actual_hash}"

    return len(errors) == 0, errors
