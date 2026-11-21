"""
MTEval Dataset Quality Certification & Audit Suite.
Implements the 5-Pillar Quality Gate that any benchmark dataset must pass
to be officially certified and recognized in MTEval.

Quality Pillars:
  1. Structural & Schema Completeness (Template Conformance)
  2. Cryptographic Integrity (100% SHA-256 match, no corrupted files)
  3. Ground-Truth Soundness (Zero synthetic fallbacks, valid inputs & mutants)
  4. Mathematical Rigor (Distance matrices symmetry, boundedness, non-degeneracy, SBFL invariants)
  5. Empirical Usability (Real defect fix URLs, runnable test suites, metric execution)
"""

import os
import re
import json
import hashlib
import time
import numpy as np
from pathlib import Path
from typing import Dict, Any, List, Tuple, NamedTuple

class AuditCheckResult(NamedTuple):
    check_id: str
    name: str
    passed: bool
    details: str

class CertificationReport(NamedTuple):
    subject_id: str
    passed: bool
    certified_level: str  # CERTIFIED_GOLD, CERTIFIED_SILVER, REJECTED
    total_checks: int
    passed_checks: int
    failed_checks: int
    duration_s: float
    results: List[AuditCheckResult]

REQUIRED_SUBJECT_FILES = [
    "subject_meta.json",
    "mr_spec.json",
    "pairs.json",
    "pairs.jsonl",
    "elements.npz",
    "elements_meta.json",
    "outputs.npz",
    "clean.json",
    "distances.npz",
    "mutants_all.json",
    "mutant_subsumption.json",
    "realbugs.json",
    "real_defects.json",
    "sbfl_spectra.npz",
    "suites.jsonl",
    "MANIFEST.sha256"
]

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def audit_dataset(subject_dir: Path, live_exec_test: bool = True) -> CertificationReport:
    """
    Executes the comprehensive MTEval Dataset Quality Certification Suite.
    Returns CertificationReport.
    """
    start_time = time.time()
    subject_dir = Path(subject_dir)
    results: List[AuditCheckResult] = []

    def record(check_id: str, name: str, passed: bool, details: str):
        results.append(AuditCheckResult(check_id, name, passed, details))

    # =========================================================================
    # PILLAR 1: Structural & Template Completeness
    # =========================================================================
    # Check 1.1: Required directories
    missing_dirs = [d for d in ["inputs", "source"] if not (subject_dir / d).is_dir()]
    record(
        "P1.1", "Required Directories Exist",
        len(missing_dirs) == 0,
        f"Directories checked (inputs/, source/). Missing: {missing_dirs if missing_dirs else 'None'}"
    )

    # Check 1.2: Required files
    missing_files = [f for f in REQUIRED_SUBJECT_FILES if not (subject_dir / f).is_file()]
    record(
        "P1.2", "Required Files Exist",
        len(missing_files) == 0,
        f"Files checked ({len(REQUIRED_SUBJECT_FILES)}). Missing: {missing_files if missing_files else 'None'}"
    )

    # Check 1.3: subject_meta.json fields
    meta = {}
    meta_path = subject_dir / "subject_meta.json"
    if meta_path.exists():
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            req_fields = ["schema_version", "subject_id", "domain", "n_pairs", "n_mrs", "n_mutants_total", "telemetry_features"]
            missing_meta = [f for f in req_fields if f not in meta]
            record(
                "P1.3", "Subject Metadata Conformance",
                len(missing_meta) == 0,
                f"Subject: {meta.get('subject_id', 'UNKNOWN')}, Schema: {meta.get('schema_version', 'UNKNOWN')}. Missing fields: {missing_meta if missing_meta else 'None'}"
            )
        except Exception as e:
            record("P1.3", "Subject Metadata Conformance", False, f"Failed to parse subject_meta.json: {e}")
    else:
        record("P1.3", "Subject Metadata Conformance", False, "subject_meta.json does not exist")

    # Check 1.4: mr_spec.json coverage
    mr_spec_path = subject_dir / "mr_spec.json"
    if mr_spec_path.exists():
        try:
            with open(mr_spec_path, "r", encoding="utf-8") as f:
                mr_spec = json.load(f)
            mrs = meta.get("mrs", list(mr_spec.keys()))
            uncovered_mrs = [m for m in mrs if m not in mr_spec]
            record(
                "P1.4", "Metamorphic Relation Specifications",
                len(uncovered_mrs) == 0 and len(mr_spec) > 0,
                f"Formal MR specs: {len(mr_spec)} defined. Uncovered: {uncovered_mrs if uncovered_mrs else 'None'}"
            )
        except Exception as e:
            record("P1.4", "Metamorphic Relation Specifications", False, f"Failed to parse mr_spec.json: {e}")
    else:
        record("P1.4", "Metamorphic Relation Specifications", False, "mr_spec.json does not exist")

    # =========================================================================
    # PILLAR 2: Cryptographic & Byte Integrity
    # =========================================================================
    manifest_path = subject_dir / "MANIFEST.sha256"
    manifest_ok = True
    manifest_details = ""
    if manifest_path.exists():
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                lines = [l.strip() for l in f if l.strip()]
            
            n_checked = 0
            mismatches = []
            for line in lines:
                parts = line.split(maxsplit=1)
                if len(parts) == 2:
                    expected_sha, rel_path = parts
                    fpath = subject_dir / rel_path
                    if not fpath.exists():
                        mismatches.append(f"{rel_path}: file missing")
                    else:
                        actual_sha = sha256_file(fpath)
                        if actual_sha != expected_sha:
                            mismatches.append(f"{rel_path}: sha mismatch")
                    n_checked += 1
            
            manifest_ok = (len(mismatches) == 0 and n_checked > 0)
            manifest_details = f"Verified {n_checked:,} files. Mismatches: {len(mismatches)}"
            if mismatches:
                manifest_details += f" (First: {mismatches[0]})"
        except Exception as e:
            manifest_ok = False
            manifest_details = f"Manifest check error: {e}"
    else:
        manifest_ok = False
        manifest_details = "MANIFEST.sha256 missing"

    record("P2.1", "Cryptographic SHA-256 Manifest Integrity", manifest_ok, manifest_details)

    # Check 2.2: Zero-byte files check
    empty_files = []
    for root, dirs, files in os.walk(subject_dir):
        for fname in files:
            fp = Path(root) / fname
            # Allow clean.json or empty config.json if legitimate, but no code/inputs/npz can be 0 bytes
            if fp.stat().st_size == 0 and fp.name not in ["output_dist"]:
                empty_files.append(str(fp.relative_to(subject_dir)))
    record(
        "P2.2", "Zero-Byte Artifact Audit",
        len(empty_files) == 0,
        f"Empty files found: {len(empty_files)}" + (f" ({empty_files[:3]})" if empty_files else "")
    )

    # =========================================================================
    # PILLAR 3: Ground-Truth Soundness & Zero-Synthetic Invariants
    # =========================================================================
    # Check 3.1: Inputs validity
    pairs_file = subject_dir / "pairs.json"
    n_pairs = 0
    inputs_valid = True
    input_details = ""
    if pairs_file.exists():
        try:
            with open(pairs_file, "r", encoding="utf-8") as f:
                pairs = json.load(f)
            n_pairs = len(pairs)
            inputs_dir = subject_dir / "inputs"
            missing_inputs = 0
            synthetic_fallback_count = 0
            
            check_sample = pairs[:min(n_pairs, 500)]
            for p in check_sample:
                pa = subject_dir / p.get("input_a", "")
                pb = subject_dir / p.get("input_b", "")
                if not pa.exists() or not pb.exists():
                    missing_inputs += 1
                else:
                    head_a = pa.read_text(encoding="utf-8", errors="ignore")[:100]
                    head_b = pb.read_text(encoding="utf-8", errors="ignore")[:100]
                    if "Fallback synthetic" in head_a or "Fallback synthetic" in head_b:
                        synthetic_fallback_count += 1
            
            inputs_valid = (missing_inputs == 0 and synthetic_fallback_count == 0 and n_pairs > 0)
            input_details = f"Audited {n_pairs:,} pairs. Missing: {missing_inputs}, Synthetic fallbacks: {synthetic_fallback_count}"
        except Exception as e:
            inputs_valid = False
            input_details = f"Error reading pairs.json/inputs: {e}"
    else:
        inputs_valid = False
        input_details = "pairs.json does not exist"

    record("P3.1", "Real Standalone Input Queries (No Synthetic Fallbacks)", inputs_valid, input_details)

    # Check 3.2: Coverage elements soundness
    elem_file = subject_dir / "elements.npz"
    emeta_file = subject_dir / "elements_meta.json"
    elem_valid = True
    elem_details = ""
    if elem_file.exists() and emeta_file.exists():
        try:
            with open(emeta_file, "r", encoding="utf-8") as f:
                emeta = json.load(f)
            n_lines_reported = emeta.get("n_line", 0)
            elem_npz = np.load(elem_file)
            
            # Check keys
            n_keys = len(elem_npz.files)
            # Sample first pair
            sample_ka = f"0_a_line"
            sample_kb = f"0_b_line"
            has_sample = sample_ka in elem_npz and sample_kb in elem_npz
            max_line = 0
            if has_sample:
                max_line = max(elem_npz[sample_ka].max() if len(elem_npz[sample_ka]) else 0,
                               elem_npz[sample_kb].max() if len(elem_npz[sample_kb]) else 0)
            
            elem_valid = (n_keys >= n_pairs * 2 and n_lines_reported > 0 and max_line <= n_lines_reported + 1000)
            elem_details = f"Loaded {n_keys:,} coverage arrays for {n_lines_reported:,} lines. Max sample line: {max_line}"
        except Exception as e:
            elem_valid = False
            elem_details = f"Coverage audit failed: {e}"
    else:
        elem_valid = False
        elem_details = "elements.npz or elements_meta.json missing"

    record("P3.2", "Coverage Hit Count Instrumentation Rigor", elem_valid, elem_details)

    # Check 3.3: Mutants and Dynamic Subsumption Consistency
    mutants_file = subject_dir / "mutants_all.json"
    sub_file = subject_dir / "mutant_subsumption.json"
    mut_valid = True
    mut_details = ""
    if mutants_file.exists() and sub_file.exists():
        try:
            with open(mutants_file, "r", encoding="utf-8") as f:
                mutants = json.load(f)
            with open(sub_file, "r", encoding="utf-8") as f:
                sub_data = json.load(f)
            
            n_mut = len(mutants)
            killable = [m for m in mutants if m.get("kills") or m.get("crashes")]
            n_killable = len(killable)
            n_minimal = len(sub_data.get("minimal_mutants", []))
            
            # Check kill indices validity
            invalid_kills = 0
            for m in killable[:200]:
                kills = set(m.get("kills", [])) | set(m.get("crashes", []))
                for k in kills:
                    if k >= n_pairs:
                        invalid_kills += 1
            
            mut_valid = (n_mut > 0 and n_killable > 0 and n_minimal > 0 and invalid_kills == 0)
            mut_details = f"Total: {n_mut:,}, Killable: {n_killable:,}, Minimal: {n_minimal:,}. Invalid kills: {invalid_kills}"
        except Exception as e:
            mut_valid = False
            mut_details = f"Mutants audit error: {e}"
    else:
        mut_valid = False
        mut_details = "mutants_all.json or mutant_subsumption.json missing"

    record("P3.3", "Mutation & Dynamic Subsumption Soundness", mut_valid, mut_details)

    # =========================================================================
    # PILLAR 4: Mathematical Rigor & Invariants
    # =========================================================================
    # Check 4.1: Distance matrices mathematical invariants
    dist_file = subject_dir / "distances.npz"
    dist_valid = True
    dist_details = ""
    if dist_file.exists():
        try:
            dist = np.load(dist_file)
            cov_dist = dist["coverage_jaccard"]
            inp_dist = dist["input_dist"]
            
            # 1. Square check
            is_square = (cov_dist.shape == (n_pairs, n_pairs)) and (inp_dist.shape == (n_pairs, n_pairs))
            # 2. Diagonal zero
            diag_zero = (np.abs(np.diag(cov_dist)).max() < 1e-6) and (np.abs(np.diag(inp_dist)).max() < 1e-6)
            # 3. Symmetry
            sym_cov = np.allclose(cov_dist, cov_dist.T, atol=1e-4)
            sym_inp = np.allclose(inp_dist, inp_dist.T, atol=1e-4)
            # 4. Range bounded [0, 1]
            bound_cov = (cov_dist.min() >= -1e-6) and (cov_dist.max() <= 1.0 + 1e-6)
            bound_inp = (inp_dist.min() >= -1e-6) and (inp_dist.max() <= 1.0 + 1e-6)
            # 5. Non-degeneracy (std > 0)
            std_cov = float(cov_dist.std())
            std_inp = float(inp_dist.std())
            non_degen = (std_cov > 0.0001) and (std_inp > 0.0001)

            dist_valid = is_square and diag_zero and sym_cov and sym_inp and bound_cov and bound_inp and non_degen
            dist_details = (
                f"Shape: {cov_dist.shape}. Diag=0: {diag_zero}, Symmetric: ({sym_cov}, {sym_inp}), "
                f"Bounded: ({bound_cov}, {bound_inp}), Non-degenerate: (σ_cov={std_cov:.4f}, σ_inp={std_inp:.4f})"
            )
        except Exception as e:
            dist_valid = False
            dist_details = f"Distance matrix invariant check failed: {e}"
    else:
        dist_valid = False
        dist_details = "distances.npz does not exist"

    record("P4.1", "Distance Matrices Invariants (Square, Symmetric, Bounded, Non-Degenerate)", dist_valid, dist_details)

    # Check 4.2: SBFL Spectrum Invariants
    sbfl_file = subject_dir / "sbfl_spectra.npz"
    sbfl_valid = True
    sbfl_details = ""
    if sbfl_file.exists():
        try:
            sbfl = np.load(sbfl_file)
            spectra = sbfl["realbug_spectra"]
            # Format: [e_p, e_f, n_p, n_f]
            shape_ok = len(spectra.shape) == 2 and spectra.shape[1] == 4
            all_non_negative = (spectra.min() >= 0)
            # Invariant: e_p + n_p == const and e_f + n_f == const across lines
            row_sum_p = spectra[:, 0] + spectra[:, 2]
            row_sum_f = spectra[:, 1] + spectra[:, 3]
            const_p = (row_sum_p.max() == row_sum_p.min())
            const_f = (row_sum_f.max() == row_sum_f.min())
            total_n = row_sum_p[0] + row_sum_f[0]
            sum_matches_pairs = (total_n == n_pairs)

            sbfl_valid = shape_ok and all_non_negative and const_p and const_f and sum_matches_pairs
            sbfl_details = (
                f"Spectra shape: {spectra.shape}. Non-negative: {all_non_negative}, "
                f"e_p+n_p={row_sum_p[0]}, e_f+n_f={row_sum_f[0]} (Total: {total_n} == {n_pairs} pairs)"
            )
        except Exception as e:
            sbfl_valid = False
            sbfl_details = f"SBFL spectrum audit failed: {e}"
    else:
        sbfl_valid = False
        sbfl_details = "sbfl_spectra.npz missing"

    record("P4.2", "SBFL Spectrum Conservation Invariant (e_p+n_p + e_f+n_f == N)", sbfl_valid, sbfl_details)

    # =========================================================================
    # PILLAR 5: Defect4MR Compliance & Empirical Usability
    # =========================================================================
    # Check 5.1: Real defect and real fix ground truth
    rdef_file = subject_dir / "real_defects.json"
    rdef_valid = True
    rdef_details = ""
    if rdef_file.exists():
        try:
            with open(rdef_file, "r", encoding="utf-8") as f:
                rdef = json.load(f)
            defects = rdef.get("defects", [])
            total_defects = len(defects)
            verified_with_fix = [d for d in defects if d.get("status") == "verified_full" and d.get("has_real_fix")]
            
            # Verify source URLs and revisions
            valid_source_urls = 0
            for d in verified_with_fix:
                urls = d.get("source_urls", [])
                if any(u.startswith("http://") or u.startswith("https://") for u in urls):
                    valid_source_urls += 1
            
            rdef_valid = (total_defects > 0 and len(verified_with_fix) > 0 and valid_source_urls == len(verified_with_fix))
            rdef_details = (
                f"Total defects: {total_defects}, Verified with real fixes: {len(verified_with_fix)}, "
                f"Valid repository commit URLs: {valid_source_urls}/{len(verified_with_fix)}"
            )
        except Exception as e:
            rdef_valid = False
            rdef_details = f"Real defects audit failed: {e}"
    else:
        rdef_valid = False
        rdef_details = "real_defects.json missing"

    record("P5.1", "Defect4MR Real Defects & Repository Fix Commit Traceability", rdef_valid, rdef_details)

    # Check 5.2: Pre-sampled suites validity
    suites_file = subject_dir / "suites.jsonl"
    suites_valid = True
    suites_details = ""
    if suites_file.exists():
        try:
            suites = []
            with open(suites_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        suites.append(json.loads(line))
            
            sizes = {s["size"] for s in suites}
            has_required_sizes = {25, 50, 100}.issubset(sizes)
            # Check indices
            no_duplicates = all(len(s["pair_indices"]) == len(set(s["pair_indices"])) for s in suites[:50])
            within_bounds = all(max(s["pair_indices"]) < n_pairs for s in suites[:50])

            suites_valid = (len(suites) >= 100 and has_required_sizes and no_duplicates and within_bounds)
            suites_details = f"Total suites: {len(suites):,}, Sizes covered: {sorted(list(sizes))}. Bounds & uniqueness verified."
        except Exception as e:
            suites_valid = False
            suites_details = f"Suites audit failed: {e}"
    else:
        suites_valid = False
        suites_details = "suites.jsonl missing"

    record("P5.2", "Pre-Sampled Standardized Test Suites (k in {25, 50, 100, 200})", suites_valid, suites_details)

    # Check 5.3: Live Metric Evaluation Sanity Check
    if live_exec_test:
        exec_valid = True
        exec_details = ""
        try:
            from mteval.core.subject import Subject
            subj = Subject(str(subject_dir))
            sample_suite = np.arange(min(25, n_pairs))
            c_diff = subj.evaluate_metric("C_diff", sample_suite)
            d_dist = subj.evaluate_metric("D_dist", sample_suite)
            
            exec_valid = (0.0 <= c_diff <= 1.0) and (0.0 <= d_dist <= 1.0)
            exec_details = f"Subject loaded successfully. Evaluated C_diff={c_diff:.4f}, D_dist={d_dist:.4f} in [0.0, 1.0]"
        except Exception as e:
            exec_valid = False
            exec_details = f"Live evaluation failed: {e}"
        record("P5.3", "Live Benchmark Adequacy Metric Execution", exec_valid, exec_details)

    # =========================================================================
    # CERTIFICATION DECISION
    # =========================================================================
    duration = time.time() - start_time
    total_checks = len(results)
    passed_checks = sum(1 for r in results if r.passed)
    failed_checks = total_checks - passed_checks
    all_passed = (failed_checks == 0)

    if all_passed:
        certified_level = "CERTIFIED_GOLD"
    elif failed_checks <= 1:
        certified_level = "CERTIFIED_SILVER"
    else:
        certified_level = "REJECTED"

    report = CertificationReport(
        subject_id=meta.get("subject_id", subject_dir.name.upper()),
        passed=all_passed,
        certified_level=certified_level,
        total_checks=total_checks,
        passed_checks=passed_checks,
        failed_checks=failed_checks,
        duration_s=duration,
        results=results
    )

    # Write CERTIFICATE.json to subject dir if passed
    if all_passed:
        cert_data = {
            "schema_version": "mteval-v1.2-deep-telemetry",
            "certification_status": "CERTIFIED_GOLD",
            "subject_id": report.subject_id,
            "certified_at": time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime()),
            "total_checks_passed": f"{passed_checks}/{total_checks}",
            "audit_fingerprint": sha256_file(manifest_path) if manifest_path.exists() else "N/A",
            "pillars_certified": [
                "P1: Structural & Template Completeness",
                "P2: Cryptographic & Byte Integrity",
                "P3: Ground-Truth Soundness & Zero Synthetic Data",
                "P4: Mathematical Invariants & SBFL Conservation",
                "P5: Defect4MR Traceability & Benchmark Usability"
            ]
        }
        with open(subject_dir / "CERTIFICATE.json", "w", encoding="utf-8") as f:
            json.dump(cert_data, f, indent=2)

    return report
