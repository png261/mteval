# MTEval Artifact Evaluation & Reproducibility Guide

[![ACM Artifacts Evaluated](https://img.shields.io/badge/ACM_Artifact-Available%20%7C%20Functional%20%7C%20Reusable-brightgreen.svg)](#)
[![Audit](https://img.shields.io/badge/Quality_Audit-14%2F14_Passed_GOLD-gold.svg)](#)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](file:///Users/png/01.%20Project/mteval/Dockerfile)

This document provides a concise, standardized guide for **Artifact Reviewers** to verify and reproduce all empirical claims, quality certifications, and adequacy evaluations in the **MTEval** paper.

---

## 🧭 Overview: Two Levels of Reproducibility

| Level | Scope | Special Environment Needed? | Typical Runtime | Hardware Needed |
| :--- | :--- | :--- | :--- | :--- |
| **Level 1: Benchmark Consumer (Reviewer Default)** | Download datasets, verify SHA-256 integrity, audit 14/14 quality checks, evaluate adequacy criteria ($C_{diff}, D_{dist}$, mutation score). | **NO special environment.** Standard Python 3.10–3.12 on macOS, Linux, or Windows (WSL). | **< 30 seconds** | 4–8 GB RAM |
| **Level 2: Benchmark Factory (Rebuilding from Raw Code)** | Recompile authentic C/C++ source code with coverage instrumentation (`-fprofile-arcs -ftest-coverage`), execute thousands of test pairs, regenerate `.gcda` telemetry. | **YES.** Requires GCC toolchain with C89/POSIX support (`gcc -std=gnu89 -w`) and Linux environment. | **5–15 minutes** | 16–32 GB RAM (for SQLite $6,000 \times 6,000$ matrices) |

---

## ⚡ Quick Start: 3 Standard Reproduction Options

### Option 1: Docker (Zero-Install, 100% Isolated — Recommended for Reviewers)

Run the full evaluation inside the official standardized Ubuntu 22.04 LTS container:

```bash
# Build the standardized container
docker build -t mteval-artifact .

# Run the 1-click reproduction script inside the container
docker run --rm mteval-artifact ./tools/repro/reproduce_all.sh
```

---

### Option 2: Python Virtual Environment (`venv` / `pip`)

Works natively on macOS, Linux, and Windows WSL:

```bash
# 1. Clone & create virtual environment
git clone https://github.com/mteval-bench/mteval.git
cd mteval
python3 -m venv .venv
source .venv/bin/activate

# 2. Install reproducible pinned dependencies
pip install -r tools/repro/requirements-frozen.txt

# 3. Execute 1-click automated reproduction
./tools/repro/reproduce_all.sh
```

---

### Option 3: Conda / Mamba Environment

```bash
conda env create -f tools/repro/environment.yml
conda activate mteval
./tools/repro/reproduce_all.sh
```

---

## 🔍 Detailed Step-by-Step Verification

### Step 1: Run Framework Regression Tests (24/24 Passed)
```bash
pytest tests/ -v
# or using built-in unittest:
python3 -m unittest discover tests -v
```
*Expected Result:* 24 passed in ~0.03s.

### Step 2: Download & Audit Benchmark Datasets (`mteval dataset audit`: 0 errors expected, warnings reported)

Reviewers have two equivalent choices for dataset acquisition:

#### Choice A: Via MTEval Built-in Zero-Dependency Downloader (Recommended)
Automatically downloads, uncompresses, and places subjects into `~/.cache/mteval/subjects/`:
```bash
mteval dataset download grep
mteval dataset download schedule
mteval dataset download replace
```

#### Choice B: Via Official / Community CLI (`zenodo-get`)
For independent verification using standard Zenodo tools without relying on MTEval's downloader:
```bash
# Install and download all packages from Zenodo Record 24424157
pip install zenodo-get
zenodo_get 24424157 -o dist/packages/

# Or via uv (zero-install):
uvx zenodo_get 24424157 -o dist/packages/
```

#### Audit the Downloaded Subjects
Once downloaded, run the 14-check certification gateway:
```bash
mteval dataset audit ~/.cache/mteval/subjects/grep
mteval dataset audit ~/.cache/mteval/subjects/schedule
mteval dataset audit ~/.cache/mteval/subjects/replace
```
*Expected Result:* Every subject passes all 14 checks across the 5 pillars:
- **Pillar 1:** Structural & Schema Completeness (16 required files, valid schema).
- **Pillar 2:** Cryptographic Manifest Integrity (0 hash mismatches, 0 empty files).
- **Pillar 3:** Real Standalone Input Queries (No synthetic fallbacks).
- **Pillar 4:** Mathematical Invariants (Square, symmetric, bounded $[0, 1]$, non-degenerate, SBFL conservation).
- **Pillar 5:** Defect4MR Traceability & Live Benchmark Adequacy Execution.

### Step 3: Evaluate Adequacy Criteria ($C_{diff}$, $D_{dist}$)
```bash
# Evaluate coverage differential on test suites
mteval evaluate --subject grep --metric C_diff
mteval evaluate --subject grep --metric D_dist

mteval evaluate --subject schedule --metric C_diff
mteval evaluate --subject replace --metric C_diff
```

---

## 📦 Factory Rebuild (Level 2: Recompiling from Scratch)

If a reviewer wants to re-run the complete compiler pipeline directly on Linux:

1. **Prerequisites:** `gcc`, `make`, `gcov`.
2. **Execute master sync and certifier:**
```bash
python3 tools/build/sync_all_official_sources.py
```
This script will:
- Fetch the authentic, official source packages from SIR UNL and upstream repos.
- Compile `<subj>_cov` with GCC `-std=gnu89 -w` and coverage flags.
- Execute test cases to populate `.gcda` branch/line coverage counters.
- Generate cryptographic `MANIFEST.sha256`.
- Repackage atomic `.tar.gz` archives into `dist/packages/`.
