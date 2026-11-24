# MTEval 5-Pillar Quality Certification Gatekeeper

[![Gatekeeper Status](https://img.shields.io/badge/Quality_Gate-CERTIFIED__GOLD-brightgreen.svg)](QUALITY_GATE.md)
[![Automated Checks](https://img.shields.io/badge/Automated_Checks-14%2F14_Passed-success.svg)](QUALITY_GATE.md)
[![Defect4MR Traceable](https://img.shields.io/badge/Defect4MR-100%25_Verified-blue.svg)](LARGE_BENCHMARK.md)

To prevent synthetic approximations, missing metadata, unverified defect claims, or corrupted files from compromising research findings, MTEval enforces an automated **5-Pillar Quality Certification Gatekeeper**.

Any dataset submitted to MTEval must pass **100% of the 14 automated audit checks** before it receives the official `CERTIFIED_GOLD` stamp and is eligible for benchmark evaluation.

---

## 🏛️ The 5 Quality Pillars

```
┌────────────────────────────────────────────────────────────────────────┐
│               MTEVAL 5-PILLAR DATASET QUALITY GATEWAY                  │
├──────────────┬──────────────┬──────────────┬──────────────┬────────────┤
│   Pillar 1   │   Pillar 2   │   Pillar 3   │   Pillar 4   │  Pillar 5  │
│  Structural  │Cryptographic │ Ground-Truth │ Mathematical │ Empirical  │
│ Completeness │  Integrity   │   Soundness  │    Rigor     │ Usability  │
└──────────────┴──────────────┴──────────────┴──────────────┴────────────┘
```

---

## 📋 Complete Audit Check Suite (14 Checks)

### Pillar 1: Structural & Schema Completeness
- **Check P1.1 — Required Directories Exist**: Verifies that both `inputs/` and `source/` exist as valid subdirectories.
- **Check P1.2 — Required Files Exist**: Checks for the presence of all 16 mandatory artifacts (`subject_meta.json`, `mr_spec.json`, `pairs.json`, etc.).
- **Check P1.3 — Subject Metadata Conformance**: Verifies schema version (`mteval-v1.2-deep-telemetry`), subject ID, language, domain, and telemetry capabilities.
- **Check P1.4 — Metamorphic Relation Specifications**: Checks that every MR referenced in test pairs has a formal algebraic specification, classification, and executable oracle rule in `mr_spec.json`.

### Pillar 2: Cryptographic & Byte Integrity
- **Check P2.1 — SHA-256 Manifest Integrity**: Hashes every file against `MANIFEST.sha256`. 100% of files must match with 0 byte corruptions or missing entries.
- **Check P2.2 — Zero-Byte Artifact Audit**: Recursively audits all files to ensure no empty (0-byte) placeholder files exist.

### Pillar 3: Ground-Truth Soundness & Zero-Synthetic Invariants
- **Check P3.1 — Real Standalone Input Queries**: Audits portable input files in `inputs/` to guarantee no synthetic fallback strings (e.g. `"Fallback synthetic"`) or missing queries exist.
- **Check P3.2 — Coverage Hit Count Rigor**: Validates that `elements.npz` contains hit-count arrays for $\ge 2 \times N$ executions, with max executed lines bounded by `elements_meta.json`.
- **Check P3.3 — Mutation & Dynamic Subsumption Soundness**: Audits mutant definitions, ensuring $N_{\text{killable}} > 0$, $N_{\text{minimal}} > 0$, and kill indices are strictly bounded by $N_{\text{pairs}}$.

### Pillar 4: Mathematical Rigor & Invariants
- **Check P4.1 — Distance Matrices Invariants**: Evaluates `distances.npz` to enforce:
  - Square shape ($N \times N$)
  - Zero diagonal ($D_{ii} = 0$)
  - Symmetry ($D = D^T$)
  - Range bounded in $[0.0, 1.0]$
  - Non-degeneracy ($\sigma_{\text{cov}} > 10^{-4}$ and $\sigma_{\text{inp}} > 10^{-4}$)
- **Check P4.2 — SBFL Spectrum Conservation**: Verifies conservation laws across all lines:
  $$e_p(l) + n_p(l) = N_{\text{pass}}, \quad e_f(l) + n_f(l) = N_{\text{fail}}, \quad N_{\text{pass}} + N_{\text{fail}} = N_{\text{total}}$$

### Pillar 5: Defect4MR Compliance & Empirical Usability
- **Check P5.1 — Real Defects & Repository Fix Commit Traceability**: Checks that real defects have `status == "verified_full"`, `has_real_fix == True`, and valid HTTP/HTTPS repository commit URLs.
- **Check P5.2 — Pre-Sampled Standardized Test Suites**: Confirms `suites.jsonl` covers required sample sizes $k \in \{25, 50, 100, 200\}$ with $\ge 100$ total suites and unique, bounded pair indices.
- **Check P5.3 — Live Benchmark Adequacy Metric Execution**: Loads the subject via `Subject(path)` and evaluates live metrics ($C_{\text{diff}}$ and $D_{\text{dist}}$), verifying non-null scores in $[0.0, 1.0]$.

---

## 🏆 Certification Levels

| Level | Criteria | Outcome |
|:---|:---|:---|
| **`CERTIFIED_GOLD`** | **14 / 14 Checks Passed (100%)** | Officially recognized and certified for benchmark research. Stamped with `CERTIFICATE.json`. |
| **`CERTIFIED_SILVER`** | 13 / 14 Checks Passed (1 minor warning) | Conditionally usable for local experiments; barred from official packaging. |
| **`REJECTED`** | $\ge 2$ Failed Checks | Rejected. Must be rebuilt using the pipelines in `tools/build/`. |

---

## 💻 Running the Quality Gatekeeper

### Via CLI

```bash
# Audit a locally cached subject
mteval dataset audit sqlite

# Audit a local directory
mteval dataset audit path/to/subject_dir
```

### Via Python API

```python
from pathlib import Path
from mteval.dataset.quality import audit_dataset

report = audit_dataset(Path("mteval_dataset/subjects/sqlite"))
print(f"Certification: {report.certified_level} ({report.passed_checks}/{report.total_checks} passed)")
for check in report.results:
    print(f"[{'PASS' if check.passed else 'FAIL'}] {check.check_id}: {check.name}")
```
