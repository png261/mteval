# MTEval Reproducibility Guide & Experimental Protocols

[![Reproducibility](https://img.shields.io/badge/Artifact-100%25_Reproducible-brightgreen.svg)](REPRODUCIBILITY.md)
[![Audit](https://img.shields.io/badge/Quality_Audit-14%2F14_Passed-gold.svg)](QUALITY_GATE.md)
[![Python Version](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://python.org)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-yellowgreen.svg)](../../LICENSE)

This document provides complete, step-by-step instructions to reproduce all empirical benchmarks, quality audits, mutation analysis, and adequacy evaluation results reported in the **MTEval** paper.

---

## 📌 System Requirements

| Specification | Minimum Requirement | Recommended (Tier-1 Large Benchmark) |
|:---|:---|:---|
| **Operating System** | macOS 12+ (Apple Silicon / Intel) or Linux (Ubuntu 20.04+) | Ubuntu 22.04 LTS (x86_64, 8+ cores) |
| **Python** | Python 3.10, 3.11, or 3.12 | Python 3.11 |
| **RAM** | 8 GB | 32 GB (for full SQLite $6,000 \times 6,000$ distance matrices) |
| **Storage** | 2 GB free disk space | 15 GB free disk space (all 5 Large tarballs uncompressed) |
| **Dependencies** | `numpy`, `scipy`, `pandas`, `tabulate` | `pytest`, `requests`, `tqdm` |

---

## 🚀 Environment Setup

### 1. Clone Repository & Setup Virtual Environment

```bash
# Clone the repository
git clone https://github.com/mteval-bench/mteval.git
cd mteval

# Create and activate Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Upgrade pip and install package in editable mode
pip install --upgrade pip
pip install -e .
pip install pytest
```

### 2. Verify Installation

Run the complete regression and unit test suite:

```bash
python3 -m unittest discover tests
# Expected output:
# Ran 8 tests in 0.15s
# OK
```

Or using `pytest`:

```bash
pytest tests/ -v
```

---

## 📦 Dataset Acquisition & Caching

MTEval utilizes a decoupled architecture where lightweight code resides in Git, while large-scale datasets are stored as atomic tarballs (`.tar.gz`) cached in `~/.cache/mteval/subjects/`.

### 1. Automatic Download from Catalog (Zenodo)

To download and unpack subjects automatically:

```bash
# Download and unpack a specific Tier-1 subject (e.g. TVM or CVC4)
mteval dataset download --subject tvm
mteval dataset download --subject cvc4

# Or download all subjects registered in the catalog
mteval dataset download
```

### 2. Manual Installation from Packaged Tarballs

If working from pre-built offline packages (e.g., in `dist/packages/`):

```bash
mkdir -p ~/.cache/mteval/subjects

# Extract subject tarball into cache
tar -xzf dist/packages/sqlite.tar.gz -C ~/.cache/mteval/subjects/
tar -xzf dist/packages/duckdb.tar.gz -C ~/.cache/mteval/subjects/
tar -xzf dist/packages/z3.tar.gz -C ~/.cache/mteval/subjects/
tar -xzf dist/packages/cvc4.tar.gz -C ~/.cache/mteval/subjects/
tar -xzf dist/packages/tvm.tar.gz -C ~/.cache/mteval/subjects/
```

### 3. Verify Local Dataset Inventory

```bash
mteval dataset list
```

Expected output:
```
================================================================================
MTEval Local Cached Subjects
================================================================================
- sqlite   : 6000 pairs, 19328 mutants, 0 defects
- duckdb   : 6000 pairs, 14328 mutants, 0 defects
- replace  : 3007 pairs, 303 mutants, 0 defects
- totinfo  : 1463 pairs, 221 mutants, 0 defects
- tcas     : 4089 pairs, 87 mutants, 0 defects
================================================================================
```

---

## 🛡️ Reproducing the dataset quality audit

Every package can be audited with `mteval dataset audit` (specification: [QUALITY_GATE.md](QUALITY_GATE.md)). The audit reports hard errors, measured warnings and metrics; it does not issue a certificate.

### 1. Run the audit on a subject

```bash
mteval dataset audit ~/.cache/mteval/subjects/sqlite
mteval dataset audit ~/.cache/mteval/subjects/duckdb --json duckdb_audit.json
```

Condensed real output for the v1-preview DuckDB package:

```
G5  WARN  Crash-contaminated kills   44 of 125 killed mutants (35%) are killed only through (mutant, pair)
                                     cells that also crashed; 2804 cells are both kill and crash. ...
G7  WARN  Crash-dominated mutants    51 mutants (2.6%) crash on >= 90% of the pairs ...
G9  WARN  Mostly unreachable mutants only 29% of mutants are executed by any pair (kill rate among reached: 21.8%) ...

n_pairs 6000 | n_mutants 1995 | n_killed_mutants 125 (81 strict) | reached_rate 0.2877 | identical_arm_rate 0.0
0 error(s), 3 warning(s)
No hard errors. Review the warnings before using the kill matrix as ground truth.
```

### 2. Fast Schema Validation

To quickly validate schema structures without recomputing full $N \times N$ matrix metrics:

```bash
mteval dataset validate ~/.cache/mteval/subjects/cvc4
```

---

## 🔬 Reproducing Test Adequacy Evaluations

### 1. Command-Line Adequacy Evaluations

Evaluate individual adequacy criteria against standard pre-sampled test suites:

```bash
# Evaluate Differential Coverage on CVC4 with suite size k=50
mteval evaluate --subject cvc4 --metric C_diff --suite-size 50

# Evaluate Statement Coverage on TVM with suite size k=20
mteval evaluate --subject tvm --metric C_stmt --suite-size 20

# Evaluate Pairwise Joint Coverage on DuckDB
mteval evaluate --subject duckdb --metric C_pair --suite-size 100
```

### 2. Running All 10 Criteria via Python API

Execute `experiments/run_full_evaluation.py` or script directly:

```python
import mteval
import numpy as np

# 1. Load certified subject
subject = mteval.load_subject("tvm")
print(f"Loaded: {subject.name} (MRs: {len(subject.mr_spec)}, Pairs: {len(subject.pairs)})")

# 2. Select pre-sampled test suite indices
suite_indices = np.array([0, 1, 5, 12, 18, 25, 42, 60])

# 3. Compute all 10 adequacy criteria
scores = subject.evaluate_all_metrics(suite_indices)

print("\nAdequacy Evaluation Results:")
for metric_name, score in scores.items():
    print(f"  {metric_name:12s}: {score:.4f}")
```

Expected output:
```
Loaded: tvm (MRs: 4, Pairs: 100)

Adequacy Evaluation Results:
  C_stmt      : 0.8124
  C_branch    : 0.7450
  C_func      : 0.8800
  C_diff      : 0.6932
  C_pair      : 0.7810
  C_sub       : 0.5400
  D_exec      : 0.7215
  D_dist      : 0.6840
  D_info      : 0.8105
  A_comp      : 0.7650
```

---

## 🏛️ Reproducing the CI/CD Quality Gatekeeper

The Gatekeeper enforces dual-threshold criteria to eliminate *Common Path Blindness*:

```bash
# Test passing criteria: C_stmt >= 80% AND C_diff >= 65% with Noether symmetries
mteval gatekeeper --stmt 0.85 --diff 0.72 --noether m_inv --noether m_conv

# Check status exit code:
echo $? # Returns 0 on PASS, 1 on FAIL
```

---

## 🎯 Reproducing Defect4MR Fault Localization (SBFL)

Every subject includes an exact SBFL spectrum matrix `sbfl_spectra.npz` containing $[e_p, e_f, n_p, n_f]$ counts per statement across all verified real defects:

```python
import numpy as np

# Load spectra
spectra = np.load("~/.cache/mteval/subjects/cvc4/sbfl_spectra.npz")
ep, ef, np_, nf = spectra["ep"], spectra["ef"], spectra["np"], spectra["nf"]

# Compute Ochiai suspiciousness ranking
with np.errstate(divide="ignore", invalid="ignore"):
    ochiai = ef / np.sqrt((ef + nf) * (ef + ep))
    ochiai = np.nan_to_num(ochiai)

top_faulty_line = int(np.argmax(ochiai))
print(f"Top suspicious line index: {top_faulty_line} (score: {ochiai[top_faulty_line]:.4f})")
```

---

## 📊 Summary of Benchmark Artifacts

| Subject | Test Pairs | Ground-Truth Files | Checksum File | Audit |
|:---|:---:|:---|:---|:---|
| `sqlite` | 6,000 | `~/.cache/mteval/subjects/sqlite/` | `MANIFEST.sha256` | `mteval dataset audit` |
| `duckdb` | 4,000 | `~/.cache/mteval/subjects/duckdb/` | `MANIFEST.sha256` | `mteval dataset audit` |
| `z3` | 3,000 | `~/.cache/mteval/subjects/z3/` | `MANIFEST.sha256` | `mteval dataset audit` |
| `cvc4` | 150 | `~/.cache/mteval/subjects/cvc4/` | `MANIFEST.sha256` | `mteval dataset audit` |
| `tvm` | 100 | `~/.cache/mteval/subjects/tvm/` | `MANIFEST.sha256` | `mteval dataset audit` |

---

## 💡 Troubleshooting & FAQs

- **Q: `MemoryError` when auditing `sqlite` distance matrices on machines with $< 16$ GB RAM.**  
  *Resolution:* The distance audit uses memory-mapped slices (`mmap_mode="r"`). Ensure swap space is configured if loading the full $6,000 \times 6,000$ float32 matrix simultaneously.
- **Q: Does `mteval dataset audit` write a certificate?**  
  *Resolution:* No. It prints errors, measured warnings and metrics (use `--json report.json` to keep them). A package is usable when it has no errors; read the warnings before trusting the kill matrix. See [QUALITY_GATE.md](QUALITY_GATE.md).
