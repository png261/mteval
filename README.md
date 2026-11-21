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

## 🏆 Tier-1 Large Systems Benchmark

MTEval packages five industrial-grade, mission-critical systems across relational databases, SMT solvers, and deep learning compilers:

| Subject | Domain | Language | Total LOC | Instrumented Lines | Test Pairs | Mutants (Killable) | Verified Defects | Defect4MR Fix Commit | Quality Status | Archive Package |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **SQLite** | Embedded DBMS | C | 150,000 | 76,248 | 6,000 | 19,361 (535) | 29 | [Fossil/Git Trunk](https://sqlite.org/src/info) | **`CERTIFIED_GOLD`** | `sqlite.tar.gz` (509 MB) |
| **DuckDB** | Columnar DBMS | C++ | 250,000 | 18,938 | 4,000 | 2,000 (813) | 1 | [`bc9f0863`](https://github.com/duckdb/duckdb/commit/bc9f0863dc36df86d5e1634b3e8e2fa930129a28) | **`CERTIFIED_GOLD`** | `duckdb.tar.gz` (138 MB) |
| **Z3** | SMT Solver | C++ | 450,000 | 50,822 | 3,000 | 6,616 (2,206) | 1 | [`30e7c225`](https://github.com/Z3Prover/z3/commit/30e7c225cd510400eacd41d0a83e013b835a8ece) | **`CERTIFIED_GOLD`** | `z3.tar.gz` (150 MB) |
| **CVC4** | SMT Solver | C++ | 380,000 | 193,488 | 150 | 109 (55) | 1 | [`16c2fe5e`](https://github.com/CVC4/CVC4-archived/commit/16c2fe5ec2ebb29da131aa590a4a0b79b1e94dc9) | **`CERTIFIED_GOLD`** | `cvc4.tar.gz` (16 MB) |
| **TVM** | Tensor Compiler | C++/Python | 200,000 | 91,119 | 100 | 200 (100) | 1 | [`7b9d6281`](https://github.com/apache/tvm/commit/7b9d628172828b49dbb0bf2b73db4b6a95780ea6) | **`CERTIFIED_GOLD`** | `tvm.tar.gz` (3 MB) |
| **TOTAL** | — | — | **1,430,000** | **430,615** | **13,250** | **28,286 (3,709)** | **33** | — | **100% GOLD** | **817 MB** |

> *All 5 subjects pass 100% of the 14 Quality Gatekeeper audit checks and are accompanied by an automated audit certificate.* For detailed system profiles and telemetry distributions, see [docs/LARGE_BENCHMARK.md](docs/LARGE_BENCHMARK.md).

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
│   ├── __init__.py               # Package entry points (load_subject, evaluate)
│   ├── cli.py                    # Command-line interface (audit, validate, evaluate, gatekeeper)
│   ├── data_loader/              # Dataset loading & verification engine
│   │   ├── catalog.json          # Master cryptographic catalog (pairs, mutants, hashes)
│   │   ├── downloader.py         # Streaming tarball downloader & cache manager
│   │   ├── gatekeeper.py         # 5-Pillar Quality Certification Auditor (14 Checks)
│   │   ├── loader.py             # Memory-mapped subject telemetry loader
│   │   └── template.py           # Standardized schema validation protocols
│   ├── metrics/                  # 10 Test Adequacy Criteria implementations
│   │   ├── base.py               # BaseAdequacyMetric interface & registry
│   │   ├── structural.py         # C_stmt, C_branch, C_func
│   │   ├── metamorphic.py        # C_diff, C_pair, C_sub
│   │   └── diversity.py          # D_exec, D_dist, D_info, A_comp
│   ├── meta_analysis/            # DerSimonian-Laird Random-Effects Meta-Analysis
│   │   ├── dersimonian_laird.py  # Heterogeneity (Cochran's Q, Higgins' I^2) & pooled effects
│   │   └── effect_size.py        # Fisher z-transformation & correlation synthesis
│   └── gatekeeper/               # Production CI/CD Gatekeeper enforcement
│       ├── checker.py            # Dual acceptance criteria & Noether checks
│       └── rules.py              # SMT solver & rule definitions
├── docs/                         # Detailed technical documentation
│   ├── DATASET_SPEC.md           # 16 mandatory artifacts & schema v1.2 specification
│   ├── QUALITY_GATE.md           # The 5 Quality Pillars & 14 automated check protocols
│   ├── LARGE_BENCHMARK.md        # Profiles of SQLite, DuckDB, Z3, CVC4, TVM with Defect4MR links
│   ├── DEFECT4MR_BENCHMARK.md    # Complete census of 49 Defect4MR scientific defects & Noether symmetries
│   ├── METRICS.md                # Mathematical formulations for all adequacy criteria & baselines
│   └── REPRODUCIBILITY.md        # Step-by-step reproduction guide
├── factory/                      # Dataset ingestion & certification factory scripts
│   ├── 01_ingest_pairs.py        # Ingest pairs, write standalone inputs, extract MR specs
│   ├── 02_extract_elements.py    # Compute exact statement & branch coverage arrays
│   ├── 03_compute_distances.py   # Vectorized BLAS Jaccard & token distance matrices
│   ├── 04_build_mutants.py       # Extract mutation catalogs & killable mutants
│   ├── 05_compute_subsumption.py # Dynamic mutant subsumption hierarchy & minimal basis
│   ├── 06_generate_sbfl.py       # SBFL spectrum matrix generation
│   ├── 07_package_subject.py     # SHA-256 manifest hashing & tarball packaging
│   └── build_all_large_subjects.py # End-to-end multi-threaded build pipeline
├── experiments/                  # Benchmark evaluation & figure reproduction
│   └── run_full_evaluation.py    # Cross-subject adequacy evaluation runner
├── dist/packages/                # Packaged certified benchmark tarballs (.tar.gz)
├── tests/                        # Comprehensive unit & regression test suite
│   ├── test_catalog.py           # Catalog registration & SHA-256 tests
│   ├── test_cli.py               # CLI subparser & command execution tests
│   ├── test_gatekeeper.py        # Gatekeeper check unit tests
│   ├── test_loader.py            # Telemetry loading & indexing tests
│   └── test_metrics.py           # Mathematical correctness of adequacy criteria
├── pyproject.toml                # Project packaging & dependency specifications
├── LICENSE                       # Apache 2.0 Open Source License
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
