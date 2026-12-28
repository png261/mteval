# ⚡ MTEval: A Multi-Scale Benchmark and Evaluation Framework for Metamorphic Testing

> **Official repository:** [mteval-bench/mteval](https://github.com/mteval-bench/mteval). This folder is the copy kept in the course repository.

[![Python Version](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://python.org)
[![Dataset audit](https://img.shields.io/badge/Dataset_audit-errors%20%2B%20measured%20warnings-blue.svg)](docs/QUALITY_GATE.md)
[![Benchmark](https://img.shields.io/badge/v1.0-11_subjects_%7C_52K_pairs-orange.svg)](#-benchmark-suite-v10-release)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-yellowgreen.svg)](../LICENSE)
[![Zenodo DOI](https://img.shields.io/badge/Zenodo_DOI-10.5281%2Fzenodo.24424157-blue.svg)](https://zenodo.org/deposit/24424157)

> **Official repository and research artifact** for the paper:  
> *"MTEval: A Multi-Scale Benchmark and Evaluation Framework for Metamorphic Testing Adequacy Criteria"*.

---

## 🗂️ Code Folder Layout

This folder (`code/`) holds all source code the team implemented. Papers, report and slides live in the sibling folders of the [repository root](../README.md).

| Path | Contents |
|:---|:---|
| `mteval/` | Python package: metrics, meta-metrics, inference, dataset audit/loader, runner, CLI |
| `experiments/` | Scripts that produce the paper's evaluation results and tables |
| `tests/` | Test suite (`pytest`) |
| `docs/` | Protocol, metric registry, dataset spec, quality gate, reproducibility |
| `tools/` | Maintainer scripts (build, publish, repro, docs generation) |
| `factory/` | Build-server scripts that produced the released dataset packages (`release_v1/`); prebuilt toolchain image of the small and medium tier: `ghcr.io/mteval-bench/mteval-dataset-builder:v1.0` (the same image in the development repository: `ghcr.io/png261/mteval-dataset-builder:v1.0`) |

---

## 📌 Executive Summary

Metamorphic Testing (MT) is a widely used method for testing systems suffering from the *Oracle Problem* (scientific computing, relational databases, SMT solvers, deep learning compilers). Instead of asserting absolute ground truth, MT checks whether the software satisfies algebraic or domain-specific **Metamorphic Relations (MRs)** across source and follow-up test inputs ($f(x') \approx g(f(x))$).

However, rigorously measuring the adequacy and fault-detection capabilities of metamorphic test suites has historically suffered from four foundational challenges:

1. **Common Path Blindness (CPB)**: Standard structural coverage criteria ($C_{\text{stmt}}, C_{\text{branch}}$) register a line or branch as "covered" if either execution touches it. When both the source input $x$ and follow-up input $x'$ execute the exact same control-flow path, the test pair explores zero metamorphic diversity while falsely inflating traditional coverage scores.
2. **Ground truth from mutants only**: Benchmarks, this one included, mostly use mutants as the ground truth. Mutants need not behave like real defects, so MTEval separates crash and timeout kills from oracle kills and adds seeded SIR faults, SQLite real bugs and the Defect4MR real defects as secondary checks.
3. **High-Volume Telemetry & Scalability Collapse**: Production software generates gigabytes of raw execution traces. Without memory-mapped sparse representations, vectorized BLAS distance kernels, and standardized schema abstractions, evaluating multi-thousand test suites becomes computationally intractable.
4. **Unchecked ground truth**: Existing test collections frequently suffer from missing queries, unverified defect records, zero-variance telemetry, and corrupted manifests.

**MTEval** is an open-source, reproducible evaluation framework and multi-scale benchmark suite that resolves these challenges through:
- **64 registered adequacy criteria** (`mteval metrics`; each lists its source paper and how it was verified in [docs/REGISTRY.md](docs/REGISTRY.md)), among them the criteria of the first design spanning structural coverage, differential arm execution ($C_{\text{diff}}$), joint execution ($C_{\text{pair}}$), dynamic mutant subsumption ($C_{\text{sub}}$), and multi-modal diversity ($D_{\text{exec}}, D_{\text{dist}}, D_{\text{info}}, A_{\text{comp}}$).
- **Benchmark (v1.0)**: SQLite, DuckDB (6,000 SQLancer pairs each) and Z3 (large tier), grep (medium) and seven SIR programs (small), with measured kill/crash matrices and per-pair coverage. See the table below for what is and is not in the release.
- **Dataset quality audit**: `mteval dataset audit` reports hard errors (integrity, structure, impossible kills) and measured ground-truth warnings (crash-contaminated kills, unreachable mutants, common-path blindness) instead of a pass/fail rating.
- **Decoupled, Memory-Mapped Telemetry**: High-performance $O(N \cdot K)$ streaming loaders backed by memory-mapped NumPy arrays (`elements.npz`, `distances.npz`; the v1.0 packages do not ship `sbfl_spectra.npz`).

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
  │ 2. Dataset quality audit (mteval dataset audit)                                                    │
  │    ├── Errors: manifest hashes, missing files, bad pair ids, out-of-range or impossible kills         │
  │    ├── Warnings: crash-contaminated kills, unreachable or crash-dominated mutants, common paths        │
  │    └── Metrics: kill rate (all / reached / strict), arm-coverage overlap                               │
  │                                   [ report: errors + warnings + metrics ]                          │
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

## 🏆 Benchmark Suite (v1.0 release)

The Zenodo record [`10.5281/zenodo.24424157`](https://doi.org/10.5281/zenodo.24424157) (version `v1.0`, published 09/12/2026, CC-BY-4.0) has eleven subjects (52,092 pairs, 49,604 valid; 44,403 mutants). Every number below was counted from the packages on 06-07/12/2026 (MD5 checked against Zenodo). Real-defect data (Defect4MR) is a separate record.

| Subject | Tier | Domain | MRs | Test pairs (valid) | Mutants | Killed | Reached by a pair | Package |
|:---|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **SQLite** | Large | DBMS | 6 | 6,000 (6,000) | 19,328 (all but 33) | 960 | 32% | `mteval_sqlite_v1.tar.gz` (761.3 MB) |
| **DuckDB** | Large | DBMS | 6 | 6,000 (5,990) | 14,328 (all but 35) | 940 | 28% | `mteval_duckdb_v1.tar.gz` (753.7 MB) |
| **Z3** | Large | SMT solver | 3 | 3,000 (2,138) | 6,628 (all) | 125 | 20% | `mteval_z3_v1.tar.gz` (595.5 MB) |
| **grep** | Medium | Text processing | 6 | 3,000 (3,000) | 2,986 (all) | 368 | 53% | `mteval_grep_v1.tar.gz` (23.0 MB) |
| **replace** | Small (SIR) | Text processing | 3 | 3,007 (2,997) | 303 | 121 | 96% | `mteval_replace_v1.tar.gz` (3.8 MB) |
| **print_tokens** | Small (SIR) | Text processing | 3 | 6,673 (6,384) | 158 | 72 | 94% | `mteval_printtokens_v1.tar.gz` (5.2 MB) |
| **print_tokens2** | Small (SIR) | Text processing | 3 | 6,651 (6,067) | 157 | 64 | 96% | `mteval_printtokens2_v1.tar.gz` (6.0 MB) |
| **schedule** | Small (SIR) | Scheduling | 3 | 6,033 (5,551) | 83 | 49 | 100% | `mteval_schedule_v1.tar.gz` (4.9 MB) |
| **schedule2** | Small (SIR) | Scheduling | 3 | 6,176 (5,936) | 124 | 42 | 100% | `mteval_schedule2_v1.tar.gz` (5.4 MB) |
| **tot_info** | Small (SIR) | Numerical | 3 | 1,463 (1,459) | 221 | 89 | 96% | `mteval_totinfo_v1.tar.gz` (1.4 MB) |
| **tcas** | Small (SIR) | Control logic | 3 | 4,089 (4,082) | 87 | 49 | 92% | `mteval_tcas_v1.tar.gz` (0.8 MB) |

> *Killed: mutants killed by at least one valid pair, crash cells included. The paper's ground truth leaves out crash and timeout cells and, for Z3, SAE pairs: SQLite 732, DuckDB 613, Z3 96 (the other subjects have no crash-only kills). CVC4 was withdrawn on 06/12/2026 (its 125 mutants are all in the command-line driver and none is killed on a valid pair); TVM, PostgreSQL and PocketFFT are not in the deposit. Run `mteval dataset audit` on a package before relying on its kill matrix (the DBMS subjects need `kill_matrix_strict` and `MS_mt_rel`).* For the per-check semantics see [docs/QUALITY_GATE.md](docs/QUALITY_GATE.md).


---

## 🔬 Defect4MR Scientific Computing & AI-for-Science Benchmark

In addition to industrial large systems, MTEval integrates the **Defect4MR Benchmark** ([Zenodo DOI: 10.5281/zenodo.21203424](https://doi.org/10.5281/zenodo.21203424)) comprising **49 recorded defects (34 verified, 15 candidates)** across **22 HPC and AI-for-Science libraries**.

Every verified defect features **two-arm discrimination** (`buggy` vs `fixed` revisions with public upstream fix commits) and is grounded in one of the **5 Noether Meta-Patterns**:

| Noether Meta-Pattern | Physical / Algebraic Symmetry | Real Defects | Verified Full | Upstream HPC & AI Projects |
|:---|:---|:---:|:---:|:---|
| **$m_{\text{mono}}$** (Monotonicity & Order) | Order-cone & Energy Minimization | **9** | 8 | Reference-LAPACK, SUNDIALS, SuiteSparse, Boost.Math, DataInterpolations.jl |
| **$m_{\text{conv}}$** (Convergence & Limits) | Asymptotic Rate & Limit Guarantees | **26** | 14 | PETSc, SUNDIALS, Trilinos, DeepXDE (PINNs), PocketFFT, CuPy, Castro |
| **$m_{\text{inv}}$** (Invariance & Symmetry) | Lie Group Equivariance & Conservation | **4** | 4 | flame/blis, GraphBLAS, SciPy.sparse |
| **$m_{\text{adj}}$** (Adjointness & Duality) | Spectral Duality & Self-Adjointness | **2** | 2 | OpenMathLib/OpenBLAS, Reference-LAPACK, icl-utk-edu/magma |
| **$m_{\text{rev}}$** (Reversibility & Trajectory)| Symplectic Invertibility & Round-trip | **8** | 6 | FFTW3, vislearn/FrEIA, lammps, SciML/OrdinaryDiffEq.jl, NumPy.fft |
| **TOTAL** | **5 patterns** | **49** | **34** | **22 Scientific Computing Libraries** |

> **Evaluating MTEval on Defect4MR.** The v1.0 table above lists only the MTEval packages: the full Defect4MR artifact is a separate Zenodo record (v1.0.1, a research artifact with its own mutation study). The v1.0 deposit holds only `defect4mr_scientific.tar.gz`, an MTEval-format conversion of it, which is not one of the eleven packages. `python experiments/run_defect4mr_evaluation.py --download` fetches and checksums it and runs the kill-matrix metrics against its real-defect detection table; results are written to [experiments/outputs/defect4mr_evaluation.md](experiments/outputs/defect4mr_evaluation.md). `--tarball defect4mr_scientific.tar.gz` evaluates the MTEval-format package instead (34 verified cases, 136 suites; per-relation real-defect labels, no crash/timeout split). Coverage-based metrics cannot be evaluated: neither archive has per-test coverage.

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
git clone https://github.com/mteval-bench/mteval.git
cd mteval

# 2. Setup virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install MTEval in editable mode
pip install -e ".[dev]"
```

### Run Tests

Verify installation with the regression test suite:

```bash
pip install -e ".[dev]"
pytest -q            # unit tests
ruff check mteval tests tools experiments
mypy
```

---

## 💡 Quickstart CLI

### 1. Dataset Management & Audit

```bash
# List all registered subjects in catalog
mteval dataset list

# Download and unpack a benchmark subject
mteval dataset download tcas

# Audit a subject directory (hard errors + measured ground-truth warnings)
mteval dataset audit ~/.cache/mteval/subjects/tcas

# Fast schema validation
mteval dataset validate ~/.cache/mteval/subjects/tcas
```

### 2. Evaluating Adequacy Criteria

```bash
# Evaluate Differential Coverage (C_diff) on tcas with suite size k=50
mteval evaluate --subject tcas --metric C_diff --suite-size 50

# Evaluate Statement Coverage (C_stmt) on replace with suite size k=20
mteval evaluate --subject replace --metric C_stmt --suite-size 20

# Evaluate Pairwise Joint Coverage (C_pair) on DuckDB
mteval evaluate --subject duckdb --metric C_pair --suite-size 100
```

---

## 💡 Quickstart Python API

### 1. Loading Datasets & Computing Metrics

```python
import mteval
import numpy as np

# Load a benchmark subject (automatically cached if not present)
subject = mteval.load_subject("tcas")
print(subject)
# <Subject: tcas (MRs: 3, Mutants: 87, Telemetry: [...])>

# Evaluate Differential Coverage on a sampled test suite
test_suite = np.array([0, 1, 5, 12, 18, 24, 42])
diff_score = subject.evaluate_metric("C_diff", test_suite)
print(f"Differential Coverage: {diff_score:.2%}")

# Evaluate all 10 adequacy criteria simultaneously
scores = subject.evaluate_all_metrics(test_suite)
for metric, val in scores.items():
    print(f"  {metric:12s}: {val:.4f}")
```

### 2. Programmatic dataset audit

```python
from mteval.dataset.quality import audit_dataset

report = audit_dataset("/path/to/subject", live_exec_test=False)

for f in report.errors:      # hard defects: do not use the dataset
    print("ERROR", f.check_id, f.message)
for f in report.warnings:    # measured biases: read before trusting the kill matrix
    print("WARN ", f.check_id, f.message)
print(report.metrics["kill_rate"], report.metrics.get("reached_rate"))
```

### 3. Real Defect Spectrum Analysis (SBFL)

```python
import numpy as np

# Load execution spectra of the Defect4MR real defects (separate Zenodo record; the MTEval v1.0 packages do not ship sbfl_spectra.npz)
spectra = np.load("~/.cache/mteval/subjects/<subject>/sbfl_spectra.npz")
ep, ef, np_, nf = spectra["ep"], spectra["ef"], spectra["np"], spectra["nf"]

# Compute Ochiai fault-localization suspiciousness scores
with np.errstate(divide="ignore", invalid="ignore"):
    ochiai = ef / np.sqrt((ef + nf) * (ef + ep))
    ochiai = np.nan_to_num(ochiai)

suspicious_lines = np.argsort(ochiai)[::-1][:5]
print("Top-5 Suspected Fault Locations:", suspicious_lines)
```

---

## 📐 Criteria of the First Design

The table lists the 15 criteria of the first design of MTEval. The registry now holds 64 measures ([docs/REGISTRY.md](docs/REGISTRY.md)); the paper evaluates the published measures MC, BCMD, k-MR, TSDm and TD against the coverage baselines, and does not claim an advantage for any project-defined variant below.

| Category | Metric | Formula Summary | Purpose / Intuition |
|:---|:---:|:---|:---|
| **Structural** | $C_{\text{stmt}}$ | $\frac{\vert\bigcup Lines(t)\vert}{N_{\text{lines}}}$ | Proportion of instrumented program statements executed. |
| **Structural** | $C_{\text{branch}}$ | $\frac{\vert\bigcup Branches(t)\vert}{N_{\text{branches}}}$ | Proportion of conditional control-flow branches taken. |
| **Structural** | $C_{\text{func}}$ | $\frac{\vert\bigcup Functions(t)\vert}{N_{\text{functions}}}$ | Proportion of functions/procedures invoked. |
| **Metamorphic** | $C_{\text{diff}}$ | $\frac{\vert\bigcup (Cov(t_{\text{src}}) \oplus Cov(t_{\text{fol}}))\vert}{N_{\text{entities}}}$ | Differential XOR coverage: **mitigates Common Path Blindness**. |
| **Metamorphic** | $C_{\text{pair}}$ | $\frac{\vert\bigcup (Cov(t_{\text{src}}) \cap Cov(t_{\text{fol}}))\vert}{N_{\text{entities}}}$ | Joint co-execution of entities across both metamorphic arms. |
| **Metamorphic** | $C_{\text{sub}}$ | $\frac{\vert\text{Killed}(T) \cap \mathcal{M}_{\text{min}}\vert}{\vert\mathcal{M}_{\text{min}}\vert}$ | As implemented (`metrics/differential/c_sub.py`): the mean of $C_{\text{diff}}$ and $C_{\text{pair}}$; despite the name, no subsumption analysis is done, and the formula on the left is the original design. |
| **Baselines** | $C_{\text{gain}}$ | $\frac{\vert\bigcup (Cov(t_{\text{fol}}) \setminus Cov(t_{\text{src}}))\vert}{N_{\text{entities}}}$ | **Follow-up Code Coverage Gain** (`followup_gain`). |
| **Baselines** | $C_{\text{common}}$ | $\frac{\vert\bigcup (Cov(t_{\text{src}}) \cap Cov(t_{\text{fol}}))\vert}{N_{\text{entities}}}$ | **Common Path Coverage** (`cov_common`). |
| **Baselines** | $C_{\text{hit\_diff}}$ | $\frac{\vert\{e \mid hits(t_{\text{src}}, e) \ne hits(t_{\text{fol}}, e)\}\vert}{N_{\text{entities}}}$ | **Hit-Count Differential Coverage** (`mc_hit`). |
| **Baselines** | $C_{\text{random}}$ | $\frac{\vert T\vert}{N_{\text{pool}}}$ | **Random Sampling Control Baseline** (`random_baseline`). |
| **Diversity** | $D_{\text{exec}}$ | $\frac{2}{k(k-1)}\sum J_{\text{cov}}(p_i, p_j)$ | Mean pairwise Jaccard distance over execution traces. |
| **Diversity** | $D_{\text{dist}}$ | $\frac{2}{k(k-1)}\sum D_{\text{input}}(p_i, p_j)$ | Mean pairwise normalized edit/token distance over test inputs. |
| **Diversity** | $D_{\text{info}}$ | $-\sum \pi(e) \log_2 \pi(e)$ | Shannon entropy of execution frequency across program entities. |
| **Composite** | $A_{\text{comp}}$ | $w_1 C_{\text{diff}} + w_2 D_{\text{exec}} + w_3 C_{\text{sub}}$ | Multi-dimensional composite adequacy score. |
| **Project-defined** | $C_{\text{diff\_entropy}}$ | $C_{\text{diff}} \times (0.6 + 0.4 H_{\text{freq}})$ | Differential entropy coverage, a variant defined by the project; the paper does not report it or claim an advantage for it. |

For formal algebraic definitions and mathematical proofs, see [docs/METRICS.md](docs/METRICS.md).

---

## 🛡️ Dataset quality audit

`mteval dataset audit <subject>` produces a report instead of a rating:

- **Errors** (the dataset must not be used): missing files, SHA-256 mismatch, non-contiguous pair ids, missing input files, kill/crash indices outside the pair range, kills on a mutant no pair reached, kills on pairs that already fail on the unmutated program, inconsistent counts, coverage indices outside the declared universe.
- **Warnings** (measured, with numbers): crash-contaminated kills, mostly unreachable mutants, crash-dominated mutants, thin ground truth, common-path blindness, small coverage universe, MR imbalance, missing provenance.
- **Metrics**: every number behind a finding (kill rate, kill rate among reached mutants, strict kill count, ...).

The audit cannot prove that kills were really measured: self-consistent fabricated data passes the structural checks, so provenance is reported, not certified. See [docs/QUALITY_GATE.md](docs/QUALITY_GATE.md).

---

## 📂 Repository Structure

```
mteval/
├── mteval/                       # Core evaluation & benchmark package
│   ├── __init__.py               # Package entry points
│   ├── cli/                      # Command-line interface, one module per command group
│   ├── core/                     # Runner, sandbox & subject abstractions
│   ├── data/                     # Packaged data: catalog.json, REAL_DEFECTS_49_MASTER.json
│   ├── data_loader/              # Download side: catalog, cache, Zenodo client, integrity
│   ├── dataset/                  # Maintainer side: template validation, quality audit, upload
│   ├── telemetry/                # Memory-mapped .npz readers/writers & SBFL spectra
│   ├── metrics/                  # Adequacy metrics, one module per metric (see docs/REGISTRY.md)
│   │   ├── base.py               # BaseAdequacyMetric interface & plugin registry
│   │   ├── coverage/             # C_stmt, C_branch, C_func
│   │   ├── differential/         # C_diff, C_pair, C_sub, C_diff_entropy
│   │   ├── metamorphic/          # MC_line, MC_branch, MC_func
│   │   ├── kmr/                  # A_kMR*, C_kMR*
│   │   ├── distance/             # SCMD ... BFHD, ED_*
│   │   ├── fault/                # MR_FDR, MR_FDR_mr, FDR_pair, MS_mt*
│   │   ├── diversity/            # D_exec, D_dist, D_info, A_comp, MR_div
│   │   └── baselines/            # C_gain, C_common, C_hit_diff, C_random
│   ├── meta_metrics/             # Meta-metrics, one module per meta-metric
│   │   ├── association/          # kendall_tau, spearman_rho, pearson_r, distance_corr, mutual_info
│   │   ├── size_control/         # partial_*, fixed_size_kendall, incremental_r2, logistic_gain
│   │   ├── binary_outcome/       # point_biserial, rank_biserial
│   │   ├── decision/             # concordance_ratio, a12_median_split, auc_roc, top10_precision, selection_regret
│   │   ├── diagnostic/           # false_security_rate, saturation_rate, false_alarm_rate
│   │   ├── dispersion/           # coeff_of_variation
│   │   └── extras/               # helpers outside evaluate_all
│   ├── inference/                # DerSimonian-Laird pooling, paired bootstrap, Holm, LaTeX/terminal reports
│   └── mutation/                 # Mutant killing, oracles
├── docs/                         # Detailed technical documentation (REGISTRY.md is generated)
├── experiments/                  # Evaluation scripts; committed results in full_v1/results*/ and tv2_v5/results/, working files in the git-ignored outputs/
├── tools/                        # Maintainer tooling
│   ├── build/                    # Ingest and telemetry builders, server pipeline
│   ├── publish/                  # Packaging and Zenodo upload (needs ZENODO_TOKEN)
│   ├── repro/                    # reproduce_all.sh, URL audit, environment files
│   └── docs/                     # generate_registry_reference.py
├── factory/release_v1/           # Build-server scripts that produced the v1 dataset packages (see its README)
├── tests/                        # Mirrors the package layout (metrics/, meta_metrics/, data/, ...)
├── pyproject.toml                # Project packaging & CLI entrypoint
└── README.md                     # Repository overview & quickstart guide
```

> `LICENSE`, `CONTRIBUTING.md` and `CHANGELOG.md` live at the [repository root](../).

---

## 📚 Documentation Index

- 📋 [**Dataset Specification (`docs/DATASET_SPEC.md`)**](docs/DATASET_SPEC.md): Full schema definitions, binary layout, and BLAS distance formulas.
- 🛡️ [**Quality Gatekeeper (`docs/QUALITY_GATE.md`)**](docs/QUALITY_GATE.md): Specification of the dataset audit: errors, warnings and measured properties.
- 🏛️ [**Large Systems Benchmark (`docs/LARGE_BENCHMARK.md`)**](docs/LARGE_BENCHMARK.md): Profiles of the three large systems of the release: SQLite, DuckDB and Z3 (CVC4 and TVM are not in v1.0).
- 🔬 [**Defect4MR Benchmark (`docs/DEFECT4MR_BENCHMARK.md`)**](docs/DEFECT4MR_BENCHMARK.md): Census of 49 recorded scientific defects (34 verified, 15 candidates) across 22 HPC/AI libraries and 5 Noether symmetries.
- 📐 [**Metrics & Formulations (`docs/METRICS.md`)**](docs/METRICS.md): Mathematical formulations and proofs for all adequacy criteria and baselines.
- 🔬 [**Reproducibility Guide (`docs/REPRODUCIBILITY.md`)**](docs/REPRODUCIBILITY.md): Complete guide to replicate all experimental figures and tables.
- ⚙️ [**INSTALL.md**](INSTALL.md): Requirements, library versions and install steps.
- ▶️ [**REPRODUCE.md**](REPRODUCE.md): Small example, recompute tables from stored results, and full rerun.

---

## 🔬 Reproducing Paper Results

The commands are in [REPRODUCE.md](REPRODUCE.md): a small example on tcas, recomputing the tables from the committed results (no data download needed), and the full rerun from the Zenodo packages. [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) gives the details of each step.

```bash
mteval dataset download tcas
mteval dataset audit ~/.cache/mteval/subjects/tcas     # a report of errors and warnings, not a certificate
( cd experiments/full_v1 && python paper_v3.py --paper ../../../paper/content )
```

---

## 📄 Citation

If you use the MTEval dataset, please cite the Zenodo record (authors and metadata as in [docs/release_v1/CITATION.cff](docs/release_v1/CITATION.cff)):

```bibtex
@dataset{mteval2026,
  author    = {Nguyễn, Hữu Phương and Nguyễn, Khánh Chi and Dương, Minh Đức and Vũ, Thị Hạnh Trang and Nguyễn, Đình Quang Anh and Nguyễn, Đức Huy and Nguyễn, Nho Quốc Việt and Huỳnh, Quyết Thắng},
  title     = {MTEval v1: metamorphic test pairs, coverage and mutant kill matrices},
  year      = {2026},
  version   = {v1.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24424157},
  url       = {https://doi.org/10.5281/zenodo.24424157}
}
```

---

## 📜 License

This project is licensed under the Apache 2.0 License - see the [LICENSE](../LICENSE) file for details.
