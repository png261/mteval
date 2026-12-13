"""
MTEval Common Dataset Template Specification (v1.2 Deep-Telemetry).
Defines the required files, schema contracts, and validation rules that EVERY subject dataset must satisfy.
"""

import json
import numpy as np
from pathlib import Path
from typing import List, Tuple

from mteval.data_loader.integrity import verify_manifest

SCHEMA_VERSION = "mteval-v1.2-deep-telemetry"

REQUIRED_SUBJECT_FILES = [
    "subject_meta.json",      # Core metadata (schema, subject, language, domain, element counts)
    "mr_spec.json",           # Formal algebraic properties & oracle definitions for all MRs
    "pairs.json",             # Test pair definitions with relative input paths
    "pairs.jsonl",            # Line-delimited JSON stream of test pairs
    "elements.npz",           # Exact execution coverage arrays (lines, branches, funcs, hits)
    "elements_meta.json",     # Coverage element metadata (n_line, n_branch, n_func)
    "outputs.npz",            # Baseline execution outputs and status digests
    "clean.json",             # Baseline run status and execution hashes
    "distances.npz",          # Precomputed pairwise diversity matrices (coverage, input, output)
    "mutants_all.json",       # Consolidated mutant definitions and execution kill outcomes
    "mutant_subsumption.json",# Dynamic mutant subsumption hierarchy & minimal mutants
    "realbugs.json",          # Historical defect records with verified fixes and commit URLs
    "real_defects.json",      # Defect4MR-standardized list of real defects
    "sbfl_spectra.npz",       # Spectrum-based fault localization matrix [e_p, e_f, n_p, n_f]
    "suites.jsonl",           # Pre-sampled evaluation test suites across sample sizes k
    "MANIFEST.sha256"         # Cryptographic SHA-256 integrity manifest
]

REQUIRED_SUBJECT_DIRS = [
    "inputs",                 # Portable, standalone input test cases ({pid}_a.*, {pid}_b.*)
    "source"                  # Snapshot of target subject source code
]

REQUIRED_META_FIELDS = [
    "schema_version",
    "subject_id",
    "name",
    "language",
    "domain",
    "n_covered_lines",
    "n_branches",
    "n_funcs",
    "n_mrs",
    "mrs",
    "n_pairs",
    "n_mutants_total",
    "n_mutants_killable",
    "n_minimal_mutants",
    "n_realbugs",
    "telemetry_features"
]

# Files of the published v1 package layout (what `mteval dataset audit` also requires).
REQUIRED_V1_FILES = [
    "subject_meta.json", "pairs.json", "clean.json", "mutants_all.json",
    "elements.npz", "elements_meta.json", "MANIFEST.sha256",
]


def _is_legacy_schema(subject_dir: Path) -> bool:
    try:
        with open(subject_dir / "subject_meta.json", "r", encoding="utf-8") as f:
            return json.load(f).get("schema_version") == SCHEMA_VERSION
    except Exception:
        return False


def _validate_v1(subject_dir: Path, verify_hashes: bool, check_expected: bool = True) -> Tuple[bool, List[str]]:
    """Structure check for the published v1 package layout (inputs are inline or referenced by path).

    Packages that declare `schema_version: "mteval-package/1"` also get the strict checks of
    `mteval.dataset.schema_v1` (docs/PACKAGE_SCHEMA_v1.md); older v1-preview packages only the layout check.
    """
    from mteval.dataset.schema_v1 import check_schema_v1, is_schema_v1

    errors: List[str] = []
    for req_file in REQUIRED_V1_FILES:
        if not (subject_dir / req_file).is_file():
            errors.append(f"Missing required file: {req_file}")
    if errors:
        return False, errors

    def load(name):
        try:
            with open(subject_dir / name, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            errors.append(f"Invalid {name}: {e}")
            return None

    meta = load("subject_meta.json")
    declared = meta.get("schema_version") if isinstance(meta, dict) else None
    if declared is not None and not is_schema_v1(meta):
        # unversioned packages are the v1 preview layout; any other declared version is unknown to this reader
        return False, [f"subject_meta.json: unsupported schema_version {declared!r} (this version of mteval reads "
                       f"'mteval-package/1' and unversioned v1-preview packages)"]
    if isinstance(meta, dict) and "subject" not in meta:
        errors.append("subject_meta.json missing required field: 'subject'")
    pairs = load("pairs.json")
    if pairs is not None:
        if not isinstance(pairs, list) or not pairs:
            errors.append("pairs.json must be a non-empty array of test pairs")
        else:
            for p in pairs[:50]:
                a, b = p.get("a", p.get("input_a")), p.get("b", p.get("input_b"))
                if a is None or b is None:
                    errors.append(f"Pair {p.get('id')} has no source/follow-up input ('a'/'b')")
                    break
                if isinstance(a, str) and isinstance(b, str) and not ((subject_dir / a).exists() and (subject_dir / b).exists()):
                    errors.append(f"Input file referenced by pair {p.get('id')} is missing")
                    break
    if not isinstance(load("clean.json"), dict):
        errors.append("clean.json must map pair ids to baseline run status")
    mutants = load("mutants_all.json")
    if mutants is not None and not isinstance(mutants, (list, dict)):
        errors.append("mutants_all.json must be a list of mutant records")
    emeta = load("elements_meta.json")
    if isinstance(emeta, dict):
        for field in ("n_line", "n_branch", "n_func"):
            if field not in emeta:
                errors.append(f"elements_meta.json missing field: '{field}'")
    try:
        with np.load(subject_dir / "elements.npz") as npz:
            if len(npz.files) == 0:
                errors.append("elements.npz contains zero array records")
    except Exception as e:
        errors.append(f"Invalid elements.npz: {e}")
    try:
        manifest = (subject_dir / "MANIFEST.sha256").read_text(encoding="utf-8").strip()
        if not manifest:
            errors.append("MANIFEST.sha256 is empty")
        elif verify_hashes:
            _, hash_errors = verify_manifest(subject_dir)
            errors.extend(f"MANIFEST.sha256: {rel}: {err}" for rel, err in hash_errors.items())
    except Exception as e:
        errors.append(f"Invalid MANIFEST.sha256: {e}")
    if is_schema_v1(meta):
        errors.extend(check_schema_v1(subject_dir, check_expected=check_expected))
    return len(errors) == 0, errors


def validate_subject_dataset(subject_dir: Path, verify_hashes: bool = False, check_expected: bool = True) -> Tuple[bool, List[str]]:
    """
    Validates a subject directory. Packages whose subject_meta.json declares the legacy
    `mteval-v1.2-deep-telemetry` schema are checked against the full legacy template; every other
    package is checked against the published v1 layout (REQUIRED_V1_FILES).
    Returns (is_valid, list_of_error_messages). With verify_hashes=True every file listed in
    MANIFEST.sha256 is also hashed (otherwise the manifest is only checked to be non-empty).
    Packages declaring `mteval-package/1` also get the strict schema checks; check_expected=False skips
    recomputing expected_metrics.json (the slowest of them).
    """
    subject_dir = Path(subject_dir)
    errors = []

    if not subject_dir.exists():
        return False, [f"Subject directory does not exist: {subject_dir}"]
    if not _is_legacy_schema(subject_dir):
        return _validate_v1(subject_dir, verify_hashes, check_expected)

    # 1. Check required directories
    for req_dir in REQUIRED_SUBJECT_DIRS:
        dp = subject_dir / req_dir
        if not dp.is_dir():
            errors.append(f"Missing required directory: {req_dir}/")

    # 2. Check required files
    for req_file in REQUIRED_SUBJECT_FILES:
        fp = subject_dir / req_file
        if not fp.is_file():
            errors.append(f"Missing required file: {req_file}")

    if errors:
        return False, errors

    # 3. Validate subject_meta.json
    try:
        with open(subject_dir / "subject_meta.json", "r", encoding="utf-8") as f:
            meta = json.load(f)
        for field in REQUIRED_META_FIELDS:
            if field not in meta:
                errors.append(f"subject_meta.json missing required field: '{field}'")
    except Exception as e:
        errors.append(f"Invalid subject_meta.json: {e}")

    # 4. Validate pairs.json & inputs/
    try:
        with open(subject_dir / "pairs.json", "r", encoding="utf-8") as f:
            pairs = json.load(f)
        if not isinstance(pairs, list) or len(pairs) == 0:
            errors.append("pairs.json must be a non-empty array of test pairs")
        else:
            n_check = min(len(pairs), 50) # Check first 50 pairs for input file existence
            for p in pairs[:n_check]:
                if "input_a" not in p or "input_b" not in p:
                    errors.append(f"Pair {p.get('id')} missing input_a or input_b path")
                    break
                pa = subject_dir / p["input_a"]
                pb = subject_dir / p["input_b"]
                if not pa.exists() or not pb.exists():
                    errors.append(f"Input file referenced by pair {p.get('id')} missing in inputs/")
                    break
    except Exception as e:
        errors.append(f"Invalid pairs.json: {e}")

    # 5. Validate elements.npz & elements_meta.json
    try:
        with open(subject_dir / "elements_meta.json", "r", encoding="utf-8") as f:
            emeta = json.load(f)
        for field in ["n_line", "n_branch", "n_func"]:
            if field not in emeta:
                errors.append(f"elements_meta.json missing field: '{field}'")
        
        with np.load(subject_dir / "elements.npz") as npz:
            if len(npz.files) == 0:
                errors.append("elements.npz contains zero array records")
    except Exception as e:
        errors.append(f"Invalid elements.npz or elements_meta.json: {e}")

    # 6. Validate distances.npz
    try:
        with np.load(subject_dir / "distances.npz") as dist:
            for k in ["coverage_jaccard", "input_dist"]:
                if k not in dist:
                    errors.append(f"distances.npz missing matrix: '{k}'")
                elif dist[k].shape[0] != dist[k].shape[1]:
                    errors.append(f"distances.npz '{k}' is not square: shape {dist[k].shape}")
    except Exception as e:
        errors.append(f"Invalid distances.npz: {e}")

    # 7. Validate real_defects.json / realbugs.json
    try:
        with open(subject_dir / "real_defects.json", "r", encoding="utf-8") as f:
            rdef = json.load(f)
        if "defects" not in rdef or not isinstance(rdef["defects"], list):
            errors.append("real_defects.json must contain a 'defects' array")
        else:
            for d in rdef["defects"][:10]:
                for field in ["defect_id", "status", "has_real_fix", "pattern", "source_urls"]:
                    if field not in d:
                        errors.append(f"Defect {d.get('defect_id')} missing field '{field}' in real_defects.json")
                        break
    except Exception as e:
        errors.append(f"Invalid real_defects.json: {e}")

    # 8. Validate MANIFEST.sha256
    try:
        with open(subject_dir / "MANIFEST.sha256", "r", encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]
        if len(lines) == 0:
            errors.append("MANIFEST.sha256 is empty")
        elif verify_hashes:
            ok, hash_errors = verify_manifest(subject_dir)
            for rel, err in hash_errors.items():
                errors.append(f"MANIFEST.sha256: {rel}: {err}")
    except Exception as e:
        errors.append(f"Invalid MANIFEST.sha256: {e}")

    is_valid = len(errors) == 0
    return is_valid, errors

# Alias for API compatibility
validate_template = validate_subject_dataset
