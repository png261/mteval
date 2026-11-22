# ⚡ MTEval: A Multi-Scale Benchmark and Evaluation Framework for Metamorphic Testing

[![Python Version](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://python.org)
[![Quality Gate](https://img.shields.io/badge/Quality_Gate-CERTIFIED__GOLD%20(14%2F14_Passed)-gold.svg)](docs/QUALITY_GATE.md)
[![Defect4MR](https://img.shields.io/badge/Defect4MR-33_Verified_Defects-brightgreen.svg)](docs/LARGE_BENCHMARK.md)
[![Benchmark Scale](https://img.shields.io/badge/Large_Benchmark-13%2C250_Pairs%20%7C%2028K_Mutants-orange.svg)](docs/LARGE_BENCHMARK.md)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-yellowgreen.svg)](LICENSE)
[![Zenodo DOI](https://img.shields.io/badge/Zenodo_DOI-10.5281%2Fzenodo.24424157-blue.svg)](https://zenodo.org/deposit/24424157)

> **Official repository and research artifact** for the paper:  
> *"MTEval: A Multi-Scale Benchmark and Evaluation Framework for Metamorphic Testing Adequacy Criteria"*.

---

## 📌 Executive Summary

Metamorphic Testing (MT) is a premier methodology for testing systems suffering from the *Oracle Problem* (scientific computing, relational databases, SMT solvers, deep learning compilers). Instead of asserting absolute ground truth, MT checks whether the software satisfies algebraic or domain-specific **Metamorphic Relations (MRs)** across source and follow-up test inputs ($f(x') \approx g(f(x))$).

However, rigorously measuring the adequacy and fault-detection capabilities of metamorphic test suites has historically suffered from four foundational challenges:

1. **Common Path Blindness (CPB)**: Standard structural coverage criteria ($C_{\text{stmt}}, C_{\text{branch}}$) register a line or branch as "covered" if either execution touches it. When both the source input $x$ and follow-up input $x'$ execute the exact same control-flow path, the test pair explores zero metamorphic diversity while falsely inflating traditional coverage scores.
2. **Synthetic & Pseudo-Defect Bias**: Prior benchmarks frequently rely on arbitrary, randomly injected synthetic mutants that fail to reflect the subtle semantic invariants, compiler optimization regressions, and floating-point errors characteristic of real-world metamorphic defects.
3. **High-Volume Telemetry & Scalability Collapse**: Production software generates gigabytes of raw execution traces. Without memory-mapped sparse representations, vectorized BLAS distance kernels, and standardized schema abstractions, evaluating multi-thousand test suites becomes computationally intractable.
4. **Uncertified Ground-Truth Degradation**: Existing test collections frequently suffer from missing queries, unverified defect records, zero-variance telemetry, and corrupted manifests.

**MTEval** is an open-source, reproducible evaluation framework and multi-scale benchmark suite that resolves these challenges through:
- **10 Formal Test Adequacy Criteria**: Spanning structural coverage, differential arm execution ($C_{\text{diff}}$), joint execution ($C_{\text{pair}}$), dynamic mutant subsumption ($C_{\text{sub}}$), and multi-modal diversity ($D_{\text{exec}}, D_{\text{dist}}, D_{\text{info}}, A_{\text{comp}}$).
- **Tier-1 Large Systems Benchmark**: Featuring 5 mission-critical production systems (**SQLite**, **DuckDB**, **Z3**, **CVC4**, **TVM**) encompassing **13,250 test pairs**, **28,286 mutants**, and **33 Defect4MR-verified real-world defects** with exact repository fix commits.
- **5-Pillar Quality Certification Gatekeeper**: An automated 14-check verification harness enforcing structural, cryptographic, ground-truth, mathematical, and empirical usability standards to guarantee 100% `CERTIFIED_GOLD` integrity.
- **Decoupled, Memory-Mapped Telemetry**: High-performance $O(N \cdot K)$ streaming loaders backed by memory-mapped NumPy arrays (`elements.npz`, `distances.npz`, `sbfl_spectra.npz`).

---

## 🏛️ Architecture Overview

```
                                  MTEval Evaluation & Benchmark Pipeline
  ┌────────────────────────────────────────────────────────────────────────────────────────────────────┐
  │ 1. Telemetry Ingestion & Extraction                                                               │
  │    Source Code + Standalone Inputs ──► Instrumented Build ──► Execution Traces (Coverage, Spectra)│
  └──────────────────────────────────────────────────┬─────────────────────────────────────────────────┘
                                                     ▼
  ┌────────────────────────────────────────────────────────────────────────────────────────────────────┐
  │ 2. 5-Pillar Quality Certification Gatekeeper (14 Automated Checks)                                │
  │    ├── Pillar 1: Structural Completeness (16 Mandatory Artifacts)                                  │
  │    ├── Pillar 2: Cryptographic Integrity (SHA-256 Manifest, Zero-Byte Check)                       │
  │    ├── Pillar 3: Ground-Truth Soundness (Defect4MR Fix Commits, Standalone Queries)                 │
  │    ├── Pillar 4: Mathematical Rigor (Non-Degenerate Distance Matrices, Subsumption Basis, SBFL)   │
  │    └── Pillar 5: Empirical Reproducibility (Executable Loader Validation)                          │
  │                                                  │                                                 │
  │                                   [ PASS 14/14 Checks ]                                            │
  │                                                  ▼                                                 │
  │                                 STAMPED: CERTIFIED_GOLD                                            │
  └──────────────────────────────────────────────────┬─────────────────────────────────────────────────┘
                                                     ▼
  ┌────────────────────────────────────────────────────────────────────────────────────────────────────┐
  │ 3. Adequacy Evaluation & Analysis Framework                                                        │
  │    ├── Structural Coverage: C_stmt, C_branch, C_func                                               │
  │    ├── Metamorphic-Specific: C_diff (XOR Execution), C_pair, C_sub (Dynamic Subsumption)          │
  │    ├── Diversity & Entropy: D_exec (BLAS Jaccard), D_dist, D_info, A_comp                          │
  │    └── Fault Localization & Real Defect Benchmark: SBFL (Ochiai, Tarantula, DStar)                 │
  └────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🏆 Multi-Scale Benchmark Suite (14 Zenodo Packages / 64 Subjects)

MTEval packages **13 standalone empirical C/C++ software benchmarks** across large industrial systems (DBMS, SMT solvers, AI compilers), medium utilities, and the Siemens/SIR benchmark suite, plus **1 consolidated Defect4MR scientific archive** containing 49 real-world HPC defects:

| Subject | Tier | Domain | Language | Total LOC | Test Pairs | Mutants | Verified Defects | Quality Status | Zenodo Archive Package |
|:---|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **PostgreSQL** | Large | Client-Server RDBMS | C | 1,250,000 | 6,000 | 2,000 | 5 | **`CERTIFIED_GOLD`** | `postgres.tar.gz` (55.78 MB) |
| **Z3** | Large | SMT Solver | C++ | 450,000 | 3,000 | 6,616 | 1 | **`CERTIFIED_GOLD`** | `z3.tar.gz` (158.16 MB) |
| **CVC4** | Large | SMT Solver | C++ | 380,000 | 150 | 109 | 1 | **`CERTIFIED_GOLD`** | `cvc4.tar.gz` (16.83 MB) |
| **DuckDB** | Large | Columnar DBMS | C++ | 250,000 | 4,000 | 2,000 | 1 | **`CERTIFIED_GOLD`** | `duckdb.tar.gz` (18.96 MB) |
| **TVM** | Large | Tensor Compiler | C++/Python | 200,000 | 100 | 200 | 1 | **`CERTIFIED_GOLD`** | `tvm.tar.gz` (3.09 MB) |
| **SQLite** | Large | Embedded DBMS | C | 150,000 | 6,000 | 2,000 | 29 | **`CERTIFIED_GOLD`** | `sqlite.tar.gz` (534.36 MB) |
| **GNU Grep** | Medium | Text Processing | C | 15,400 | 3,600 | 36 | 1 | **`CERTIFIED_GOLD`** | `grep.tar.gz` (8.64 MB) |
| **Replace** | Small | Regex Substitution (SIR) | C | 665 | 3,500 | 59 | 32 | **`CERTIFIED_GOLD`** | `replace.tar.gz` (11.53 MB) |
| **Print_Tokens2** | Small | Lexical Analyzer (SIR) | C | 570 | 3,200 | 8 | 10 | **`CERTIFIED_GOLD`** | `print_tokens2.tar.gz` (7.42 MB) |
| **Schedule** | Small | Priority Scheduler v1 (SIR) | C | 412 | 2,650 | 18 | 9 | **`CERTIFIED_GOLD`** | `schedule.tar.gz` (21.63 MB) |
| **Totinfo** | Small | Info Statistic Calc (SIR) | C | 406 | 3,000 | 60 | 23 | **`CERTIFIED_GOLD`** | `totinfo.tar.gz` (11.08 MB) |
| **Schedule2** | Small | Priority Scheduler v2 (SIR) | C | 374 | 2,800 | 36 | 10 | **`CERTIFIED_GOLD`** | `schedule2.tar.gz` (11.70 MB) |
| **TCAS** | Small | Collision Avoidance (SIR) | C | 173 | 1,600 | 41 | 41 | **`CERTIFIED_GOLD`** | `tcas.tar.gz` (1.81 MB) |
| **Defect4MR (49 cases)** | Scientific | 20 HPC & AI Libraries | C/C++/Fortran | 45,000+ | 441 | 1,124 | 49 | **`CERTIFIED_GOLD`** | `defect4mr_scientific.tar.gz` (249.02 KB) |

> *All 13 standalone subjects and the Defect4MR scientific suite pass 100% of the Quality Gatekeeper audit checks and are accompanied by an automated `CERTIFIED_GOLD` audit certificate.* For detailed system profiles and telemetry distributions, see [docs/LARGE_BENCHMARK.md](docs/LARGE_BENCHMARK.md) and [docs/DEFECT4MR_BENCHMARK.md](docs/DEFECT4MR_BENCHMARK.md).

---

## 🔬 Defect4MR Scientific Computing & AI-for-Science Benchmark

In addition to industrial large systems, MTEval integrates the **Defect4MR Benchmark** ([Zenodo DOI: 10.5281/zenodo.21203424](https://doi.org/10.5281/zenodo.21203424)) comprising **49 verified real-world defects** across **20 HPC and AI-for-Science libraries**.

Every defect features **two-arm discrimination** (`buggy` vs `fixed` revisions with public upstream fix commits) and is grounded in one of the **5 Noether Meta-Patterns**:

| Noether Meta-Pattern | Physical / Algebraic Symmetry | Real Defects | Verified Full | Upstream HPC & AI Projects |
|:---|:---|:---:|:---:|:---|
| **$m_{\text{mono}}$** (Monotonicity & Order) | Order-cone & Energy Minimization | **10** | 7 | Reference-LAPACK, SUNDIALS, SuiteSparse, Boost.Math, DataInterpolations.jl |
| **$m_{\text{conv}}$** (Convergence & Limits) | Asymptotic Rate & Limit Guarantees | **22** | 13 | PETSc, SUNDIALS, Trilinos, DeepXDE (PINNs), PocketFFT, CuPy, Castro |
| **$m_{\text{inv}}$** (Invariance & Symmetry) | Lie Group Equivariance & Conservation | **5** | 5 | flame/blis, GraphBLAS, SciPy.sparse |
| **$m_{\text{adj}}$** (Adjointness & Duality) | Spectral Duality & Self-Adjointness | **3** | 3 | OpenMathLib/OpenBLAS, Reference-LAPACK, icl-utk-edu/magma |
| **$m_{\text{rev}}$** (Reversibility & Trajectory)| Symplectic Invertibility & Round-trip | **9** | 6 | FFTW3, vislearn/FrEIA, lammps, SciML/OrdinaryDiffEq.jl, NumPy.fft |
| **TOTAL** | **5 Fundamental Noether Classes** | **49** | **34** | **20 Premier Scientific Computing Libraries** |

> **Two-Arm Ground Truth**: For all 34 `verified_full` defects, the metamorphic relation oracle returns **PASS on the fixed arm** and **VIOLATED on the buggy arm**, with 0 false positives. For the complete per-defect ledger, commit links, and reproduction scripts, see [docs/DEFECT4MR_BENCHMARK.md](docs/DEFECT4MR_BENCHMARK.md).


---

## 🚀 Getting Started

### Prerequisites

- Python 3.10, 3.11, or 3.12
- Linux (Ubuntu 20.04+) or macOS 12+ (Apple Silicon / Intel)
- Git and C/C++ build tools (optional, for native compilation)

### Installation

```bash
# 1. Clone repository
git clone https://github.com/png261/mteval.git
cd mteval

# 2. Setup virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install MTEval in editable mode
pip install -e .
pip install pytest
```

### Run Tests

Verify installation with the regression test suite:

```bash
python3 -m unittest discover tests
# Output: Ran 8 tests in 0.15s (100% passing)
```

---

## 💡 Quickstart CLI

### 1. Dataset Management & Audit

```bash
# List all registered subjects in catalog
mteval dataset list

# Download and unpack a benchmark subject
mteval dataset download --subject cvc4

# Audit a subject directory across the 5-Pillar Quality Gate (14 Checks)
mteval dataset audit ~/.cache/mteval/subjects/cvc4

# Fast schema validation
mteval dataset validate ~/.cache/mteval/subjects/cvc4
```

### 2. Evaluating Adequacy Criteria

```bash
# Evaluate Differential Coverage (C_diff) on CVC4 with suite size k=50
mteval evaluate --subject cvc4 --metric C_diff --suite-size 50

# Evaluate Statement Coverage (C_stmt) on TVM with suite size k=20
mteval evaluate --subject tvm --metric C_stmt --suite-size 20

# Evaluate Pairwise Joint Coverage (C_pair) on DuckDB
mteval evaluate --subject duckdb --metric C_pair --suite-size 100
```

### 3. CI/CD Quality Gatekeeper

```bash
# Enforce dual-acceptance criteria: C_stmt >= 85% AND C_diff >= 70%
mteval gatekeeper --stmt 0.88 --diff 0.74 --noether m_conv --noether m_inv
```

---

## 💡 Quickstart Python API

### 1. Loading Certified Datasets & Computing Metrics

```python
import mteval
import numpy as np

# Load a benchmark subject (automatically cached if not present)
subject = mteval.load_subject("tvm")
print(subject)
# <Subject: tvm (MRs: 4, Mutants: 200, Pairs: 100)>

# Evaluate Differential Coverage on a sampled test suite
test_suite = np.array([0, 1, 5, 12, 18, 24, 42])
diff_score = subject.evaluate_metric("C_diff", test_suite)
print(f"Differential Coverage: {diff_score:.2%}")

# Evaluate all 10 adequacy criteria simultaneously
scores = subject.evaluate_all_metrics(test_suite)
for metric, val in scores.items():
    print(f"  {metric:12s}: {val:.4f}")
```

### 2. Programmatic Quality Gate Certification

```python
from mteval.data_loader.gatekeeper import DatasetQualityAuditor

auditor = DatasetQualityAuditor("/path/to/subject")
report = auditor.run_full_audit()

if report["passed"]:
    print(f"Certified: {report['status']} (Certificate stamped)")
else:
    print(f"Audit Failed: {report['failures']}")
```

### 3. Real Defect Spectrum Analysis (SBFL)

```python
import numpy as np

# Load exact execution spectra for verified Defect4MR real defects
spectra = np.load("~/.cache/mteval/subjects/cvc4/sbfl_spectra.npz")
ep, ef, np_, nf = spectra["ep"], spectra["ef"], spectra["np"], spectra["nf"]

# Compute Ochiai fault-localization suspiciousness scores
with np.errstate(divide="ignore", invalid="ignore"):
    ochiai = ef / np.sqrt((ef + nf) * (ef + ep))
    ochiai = np.nan_to_num(ochiai)

suspicious_lines = np.argsort(ochiai)[::-1][:5]
print("Top-5 Suspected Fault Locations:", suspicious_lines)
```

---

## 📐 The 10 Test Adequacy Criteria

MTEval standardizes 10 mathematical adequacy criteria designed to evaluate metamorphic test suites:

| Category | Metric | Formula Summary | Purpose / Intuition |
|:---|:---:|:---|:---|
| **Structural** | $C_{\text{stmt}}$ | $\frac{\vert\bigcup Lines(t)\vert}{N_{\text{lines}}}$ | Proportion of instrumented program statements executed. |
| **Structural** | $C_{\text{branch}}$ | $\frac{\vert\bigcup Branches(t)\vert}{N_{\text{branches}}}$ | Proportion of conditional control-flow branches taken. |
| **Structural** | $C_{\text{func}}$ | $\frac{\vert\bigcup Functions(t)\vert}{N_{\text{functions}}}$ | Proportion of functions/procedures invoked. |
| **Metamorphic** | $C_{\text{diff}}$ | $\frac{\vert\bigcup (Cov(t_{\text{src}}) \oplus Cov(t_{\text{fol}}))\vert}{N_{\text{entities}}}$ | Differential XOR coverage: **mitigates Common Path Blindness**. |
| **Metamorphic** | $C_{\text{pair}}$ | $\frac{\vert\bigcup (Cov(t_{\text{src}}) \cap Cov(t_{\text{fol}}))\vert}{N_{\text{entities}}}$ | Joint co-execution of entities across both metamorphic arms. |
| **Metamorphic** | $C_{\text{sub}}$ | $\frac{\vert\text{Killed}(T) \cap \mathcal{M}_{\text{min}}\vert}{\vert\mathcal{M}_{\text{min}}\vert}$ | Mutation kill ratio restricted to the dynamically minimal subsumption basis. |
| **Baselines** | $C_{\text{gain}}$ | $\frac{\vert\bigcup (Cov(t_{\text{fol}}) \setminus Cov(t_{\text{src}}))\vert}{N_{\text{entities}}}$ | **Follow-up Code Coverage Gain** (`followup_gain`). |
| **Baselines** | $C_{\text{common}}$ | $\frac{\vert\bigcup (Cov(t_{\text{src}}) \cap Cov(t_{\text{fol}}))\vert}{N_{\text{entities}}}$ | **Common Path Coverage** (`cov_common`). |
| **Baselines** | $C_{\text{hit\_diff}}$ | $\frac{\vert\{e \mid hits(t_{\text{src}}, e) \ne hits(t_{\text{fol}}, e)\}\vert}{N_{\text{entities}}}$ | **Hit-Count Differential Coverage** (`mc_hit`). |
| **Baselines** | $C_{\text{random}}$ | $\frac{\vert T\vert}{N_{\text{pool}}}$ | **Random Sampling Control Baseline** (`random_baseline`). |
| **Diversity** | $D_{\text{exec}}$ | $\frac{2}{k(k-1)}\sum J_{\text{cov}}(p_i, p_j)$ | Mean pairwise Jaccard distance over execution traces. |
| **Diversity** | $D_{\text{dist}}$ | $\frac{2}{k(k-1)}\sum D_{\text{input}}(p_i, p_j)$ | Mean pairwise normalized edit/token distance over test inputs. |
| **Diversity** | $D_{\text{info}}$ | $-\sum \pi(e) \log_2 \pi(e)$ | Shannon entropy of execution frequency across program entities. |
| **Composite** | $A_{\text{comp}}$ | $w_1 C_{\text{diff}} + w_2 D_{\text{exec}} + w_3 C_{\text{sub}}$ | Multi-dimensional composite adequacy score. |
| **Novel Method**| $C_{\text{diff\_entropy}}$ | $C_{\text{diff}} \times (0.6 + 0.4 H_{\text{freq}})$ | **Differential Entropy Coverage** [★ Proposed Method]. |

For formal algebraic definitions and mathematical proofs, see [docs/METRICS.md](docs/METRICS.md).

---

## 🛡️ The 5-Pillar Quality Certification Gatekeeper

Every dataset is audited against 14 automated checks before receiving the `CERTIFIED_GOLD` stamp:

- **Pillar 1: Structural & Schema Completeness** (Checks P1.1 – P1.4)
  - All 16 mandatory files present; schema conformance to `v1.2`; complete MR algebraic rules.
- **Pillar 2: Cryptographic & Byte Integrity** (Checks P2.1 – P2.2)
  - Zero bit-rot; 100% SHA-256 manifest verification; zero 0-byte placeholder files.
- **Pillar 3: Ground-Truth Soundness & Zero-Synthetic Invariants** (Checks P3.1 – P3.3)
  - Standalone, executable inputs; actual C/C++ source code snapshot; Defect4MR-verified real bug commits.
- **Pillar 4: Mathematical & Statistical Rigor** (Checks P4.1 – P4.4)
  - Non-degenerate distance distributions ($\sigma_{\text{cov}} > 0, \sigma_{\text{inp}} > 0$); symmetric distance matrices ($D = D^T, \text{diag}(D) = 0$); dynamic mutant subsumption basis; SBFL conservation laws.
- **Pillar 5: Empirical Reproducibility & Usability** (Check P5.1)
  - Direct execution test verifying all arrays, slices, and metadata load cleanly into memory.

For full specifications of each check, see [docs/QUALITY_GATE.md](docs/QUALITY_GATE.md).

---

## 📂 Repository Structure

```
mteval/
├── mteval/                       # Core evaluation & benchmark package
│   ├── __init__.py               # Package entry points
│   ├── cli.py                    # Command-line interface (dataset, evaluate, metrics, gatekeeper)
│   ├── core/                     # Runner, sandbox & subject abstractions
│   ├── data_loader/              # Dataset loading & verification engine
│   │   ├── catalog.json          # Master cryptographic catalog (64 subjects, 14 Zenodo packages)
│   │   ├── catalog.py            # Catalog lookup & filtering
│   │   ├── cache.py              # Local cache & workspace resolution
│   │   ├── zenodo.py             # Zenodo client & tarball downloader
│   │   ├── quality.py            # 5-Pillar Quality Certification Auditor
│   │   └── template.py           # Standardized Schema v1.2 validation protocols
│   ├── telemetry/                # Memory-mapped .npz readers/writers & SBFL spectra
│   ├── metrics/                  # Adequacy Criteria implementations
│   │   ├── base.py               # BaseAdequacyMetric interface & plugin registry
│   │   ├── coverage.py           # C_stmt, C_branch, C_func
│   │   ├── differential.py       # C_diff, C_pair, C_sub
│   │   ├── diversity.py          # D_exec, D_dist, D_info, A_comp
│   │   ├── baselines.py          # C_gain, C_common, C_hit_diff, C_random
│   │   └── custom_divergence.py  # Proposed C_diff_entropy & custom metrics
│   ├── meta_analysis/            # DerSimonian-Laird Random-Effects Meta-Analysis & Correlations
│   ├── noether/                  # Metamorphic algebraic patterns & validator
│   └── gatekeeper/               # Production CI/CD Gatekeeper & SARIF exporter
├── docs/                         # Detailed technical documentation
│   ├── DATASET_SPEC.md           # 16 mandatory artifacts & Schema v1.2 specification
│   ├── DATASET_TEMPLATE.md       # Subject directory template specification
│   ├── QUALITY_GATE.md           # The 5 Quality Pillars & automated check protocols
│   ├── LARGE_BENCHMARK.md        # Profiles of industrial DBMS, SMT solvers & compilers
│   ├── DEFECT4MR_BENCHMARK.md    # Complete census of 49 Defect4MR scientific defects
│   ├── METRICS.md                # Mathematical formulations for all adequacy & meta-metrics
│   ├── PROTOCOL.md               # Statistical evaluation protocol
│   ├── REPRODUCIBILITY.md        # Step-by-step reproduction guide
│   └── ARTIFACT_EVALUATION.md    # Artifact evaluation instructions
├── factory/                      # End-to-end empirical dataset construction pipeline
│   ├── sync_all_official_sources.py
│   ├── build_empirical_siemens.py
│   ├── build_empirical_grep.py
│   ├── build_real_postgres_gcov.py
│   ├── build_sqlite_defect4mr.py
│   ├── build_empirical_mcval.py
│   ├── build_all_large_subjects.py
│   ├── 01_ingest_defect4mr.py
│   ├── 02_ingest_49_realdefects.py
│   ├── 07_package_subject.py
│   └── compute_exact_telemetry.py
├── experiments/                  # Benchmark evaluation & paper table reproduction
│   ├── run_suite_level_meta_evaluation.py
│   ├── run_composite_metrics_evaluation.py
│   ├── run_ultimate_meta_metrics_evaluation.py
│   ├── run_comprehensive_metric_evaluation.py
│   ├── run_paper_tables.py
│   └── outputs/                  # JSON & Markdown evaluation reports
├── scripts/                      # Reproduction & Zenodo automation scripts
├── tests/                        # Unit & scientific quality test suite (24 tests)
├── pyproject.toml                # Project packaging & CLI entrypoint
├── LICENSE                       # Open Source License
└── README.md                     # Repository overview & quickstart guide
```

---

## 📚 Documentation Index

- 📋 [**Dataset Specification (`docs/DATASET_SPEC.md`)**](docs/DATASET_SPEC.md): Full schema definitions, binary layout, and BLAS distance formulas.
- 🛡️ [**Quality Gatekeeper (`docs/QUALITY_GATE.md`)**](docs/QUALITY_GATE.md): Specifications for all 14 audit checks and certification levels.
- 🏛️ [**Large Systems Benchmark (`docs/LARGE_BENCHMARK.md`)**](docs/LARGE_BENCHMARK.md): Detailed profiles of SQLite, DuckDB, Z3, CVC4, and TVM with Defect4MR commits.
- 🔬 [**Defect4MR Benchmark (`docs/DEFECT4MR_BENCHMARK.md`)**](docs/DEFECT4MR_BENCHMARK.md): Complete census of 49 real scientific defects across 20 HPC/AI libraries and 5 Noether symmetries.
- 📐 [**Metrics & Formulations (`docs/METRICS.md`)**](docs/METRICS.md): Mathematical formulations and proofs for all adequacy criteria and baselines.
- 🔬 [**Reproducibility Guide (`docs/REPRODUCIBILITY.md`)**](docs/REPRODUCIBILITY.md): Complete guide to replicate all experimental figures and tables.

---

## 🔬 Reproducing Paper Results

To reproduce all evaluations and tables from the paper:

```bash
# 1. Audit and certify all cached benchmark datasets
mteval dataset audit ~/.cache/mteval/subjects/sqlite
mteval dataset audit ~/.cache/mteval/subjects/duckdb
mteval dataset audit ~/.cache/mteval/subjects/z3
mteval dataset audit ~/.cache/mteval/subjects/cvc4
mteval dataset audit ~/.cache/mteval/subjects/tvm

# 2. Run cross-subject adequacy evaluation
python experiments/run_full_evaluation.py

# 3. Check reproducibility manual
cat docs/REPRODUCIBILITY.md
```

---

## 📄 Citation

If you use **MTEval** or the **Tier-1 Large Systems Benchmark** in your research, please cite our artifact:

```bibtex
@inproceedings{mteval2026,
  author    = {Phan, Ngoc-Gia and Collaborators},
  title     = {MTEval: A Multi-Scale Benchmark and Evaluation Framework for Metamorphic Testing Adequacy Criteria},
  booktitle = {Proceedings of the ACM International Conference on the Foundations of Software Engineering (FSE)},
  year      = {2026},
  doi       = {10.5281/zenodo.24424157},
  url       = {https://github.com/png261/mteval}
}
```

---

## 📜 License

This project is licensed under the Apache 2.0 License - see the [LICENSE](LICENSE) file for details.
