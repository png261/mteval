# ⚡ MTEval: A Multi-Scale Benchmark and Evaluation Framework for Metamorphic Testing

[![Python Version](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://python.org)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-yellowgreen.svg)](LICENSE)

> [!WARNING]
> **Status (audit of 2026-11-22).** The packages built before this date must not be used for results:
> the kill matrices of Z3, CVC4 and TVM were generated from the mutant index (e.g. `idx % 3`), TVM coverage
> contained md5-derived lines, the Siemens/grep tier has hand-written coverage and random kills, and the
> large-subject real-defect records had hand-typed detecting pairs. The factory now refuses to build without
> measured data (see [Data provenance](#-data-provenance)); the packages have to be rebuilt from the released
> kits and measured kill matrices.

> Research artifact (work in progress) of the MTEval benchmark for metamorphic-testing adequacy criteria.
> No paper has been published yet.

---

## 📌 Executive Summary

Metamorphic Testing (MT) is a premier methodology for testing systems suffering from the *Oracle Problem* (scientific computing, relational databases, SMT solvers, deep learning compilers). Instead of asserting absolute ground truth, MT checks whether the software satisfies algebraic or domain-specific **Metamorphic Relations (MRs)** across source and follow-up test inputs ($f(x') \approx g(f(x))$).

However, rigorously measuring the adequacy and fault-detection capabilities of metamorphic test suites has historically suffered from four foundational challenges:

1. **Common Path Blindness (CPB)**: Standard structural coverage criteria ($C_{\text{stmt}}, C_{\text{branch}}$) register a line or branch as "covered" if either execution touches it. When both the source input $x$ and follow-up input $x'$ execute the exact same control-flow path, the test pair explores zero metamorphic diversity while falsely inflating traditional coverage scores.
2. **Synthetic & Pseudo-Defect Bias**: Prior benchmarks frequently rely on arbitrary, randomly injected synthetic mutants that fail to reflect the subtle semantic invariants, compiler optimization regressions, and floating-point errors characteristic of real-world metamorphic defects.
3. **High-Volume Telemetry & Scalability Collapse**: Production software generates gigabytes of raw execution traces. Without memory-mapped sparse representations, vectorized BLAS distance kernels, and standardized schema abstractions, evaluating multi-thousand test suites becomes computationally intractable.
4. **Uncertified Ground-Truth Degradation**: Existing test collections frequently suffer from missing queries, unverified defect records, zero-variance telemetry, and corrupted manifests.

**MTEval** provides:
- **Adequacy criteria** in `mteval/metrics/`: statement coverage, differential coverage ($C_{	ext{diff}}$, the line-level Metamorphic Coverage), pair/common coverage, follow-up gain, hit-count differential coverage, diversity measures and a proposed $C_{	ext{diff\_entropy}}$.
- **Large tier**: SQLite, DuckDB, Z3, CVC4, TVM, built from the Metamorphic Coverage artifact via the mc-validity kits (see the status table below; packages are being rebuilt).
- **Scientific tier**: the Defect4MR defect records and a measured PocketFFT package.
- **Quality gate**: 14 structural checks (`mteval/data_loader/quality.py`); they do not establish provenance.
- **Lazy per-pair loading** of `elements.npz` (lines with hit buckets, branches, functions).

---

## 🏛️ Pipeline

```
 released kit (pairs, gcov coverage, clean baseline)  +  measured kill matrix (./mc mutants)
        │
        ▼
 factory/build_*.py  ── stops if measured data is missing (no formulas, no random values)
        │
        ▼
 package (.tar.gz) ── quality gate (structure) ── Zenodo
        │
        ▼
 mteval.Subject  ──  metrics on sampled suites  ──  experiments/test_new_method.py
                                                     (fixed suite size, measured mutation score)
```

---

## 🏆 Tier-1 Large Systems Benchmark

The large tier reuses the test pools, gcov coverage and Mull mutants of the Metamorphic Coverage artifact
(Ba, Jiang, Rigger, ISSTA 2026) as rebuilt and verified by the mc-validity kits.

| Subject | Data in the current package (built before 2026-11-22) | Kill matrix in the current package | Real defects | To do |
|:---|:---|:---|:---|:---|
| **SQLite** | kit `sqlite/v1` (6,000 pairs) | 535 of 19,361 mutants killed; origin of the kill file not traced | 29 records from `realbugs.json`, origin not traced | trace kills and real-bug replay |
| **DuckDB** | 4-MR pilot, 4,000 pairs (kit `duckdb/v1` has 6 MRs, 6,000 pairs) | measured, 2,000-mutant sample | 1 hand-typed record (fix already in v0.5.1) | rebuild from `duckdb/v1` |
| **Z3** | 3,000 pairs, not a released kit | **generated from the mutant index** | 1 record; the "fix" `30e7c225` is the artifact's old buggy checkout | rebuild when the Z3 kit is released |
| **CVC4** | smoke kit, 150 pairs | **generated from the mutant index** | 1 record; the "fix" `16c2fe5e` is the artifact's old buggy checkout | rebuild when the CVC4 kit is released |
| **TVM** | smoke kit, 100 pairs; coverage altered with md5-derived lines | **generated from the mutant index**, first 200 mutants | 1 hand-typed record (PR #17039, not replayed) | rebuild from `tvm/v2` |

Build from released kits (the builder stops if a kit or a measured kill matrix is missing):

```bash
export MTEVAL_KIT_DUCKDB=$MC_RELEASES/duckdb/v1        # pairs.json, elements.npz, elements_meta.json, clean.json
export MTEVAL_KILLS_DUCKDB=/path/to/duckdb/mutants     # per-mutant results of `./mc mutants duckdb`
python factory/build_all_large_subjects.py duckdb
```

---

## 🔬 Defect4MR Scientific Computing & AI-for-Science Benchmark

MTEval includes the defect records of **Defect4MR** by Meng Li, Xiaohua Yang, Jie Liu and Shiyu Yan
([Zenodo DOI 10.5281/zenodo.21203424](https://doi.org/10.5281/zenodo.21203424), licensed CC-BY-4.0 / Apache-2.0).
`mteval/data_loader/REAL_DEFECTS_49_MASTER.json` contains **49 records: 34 `verified_full` and 15 `candidate_full`**
(candidates may have no known fix). Changes made by MTEval: the Noether pattern is assigned by keyword matching and
the `cdiff_sensitive` flag is set to `true` for all records without a measurement; both are MTEval annotations,
not Defect4MR data.

Counts from `REAL_DEFECTS_49_MASTER.json`:

| Pattern | Records | `verified_full` |
|:---|:---:|:---:|
| $m_{\text{conv}}$ (Convergence & Limits) | 26 | 14 |
| $m_{\text{mono}}$ (Monotonicity & Order) | 9 | 8 |
| $m_{\text{rev}}$ (Reversibility & Round-trip) | 8 | 6 |
| $m_{\text{inv}}$ (Invariance & Symmetry) | 4 | 4 |
| $m_{\text{adj}}$ (Adjointness & Duality) | 2 | 2 |
| **Total** | **49** | **34** |

Known issue: E-SUNDIALS-005 links GitHub PR #325, which is a different PR (the fix was an internal Bitbucket PR).
Of the scientific subjects only `pocketfft` ships measured telemetry (gcov coverage, compiled and executed mutants);
the other entries are defect records without pairs.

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
python3 -m pytest tests
```

---

## 💡 Quickstart CLI

### 1. Dataset Management & Audit

```bash
# List all registered subjects in catalog
mteval dataset list

# Download and unpack a benchmark subject
mteval dataset download cvc4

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
from mteval.data_loader.quality import audit_dataset

report = audit_dataset("/path/to/subject")
print(report.certified_level, f"{report.passed_checks}/{report.total_checks}")
for r in report.results:
    if not r.passed:
        print(r.check_id, r.details)
# Note: the gate checks structure and consistency, not where the data came from.
```

### 3. Real Defect Spectrum Analysis (SBFL)

```python
import numpy as np

# Spectra [e_p, e_f, n_p, n_f] per line, where "failing" = the pair kills at least one mutant
# (mutant-kill spectra; the key is called realbug_spectra for historical reasons)
s = np.load("~/.cache/mteval/subjects/sqlite/sbfl_spectra.npz")["realbug_spectra"]
ep, ef, np_, nf = s[:, 0], s[:, 1], s[:, 2], s[:, 3]

# Compute Ochiai fault-localization suspiciousness scores
with np.errstate(divide="ignore", invalid="ignore"):
    ochiai = ef / np.sqrt((ef + nf) * (ef + ep))
    ochiai = np.nan_to_num(ochiai)

suspicious_lines = np.argsort(ochiai)[::-1][:5]
print("Top-5 Suspected Fault Locations:", suspicious_lines)
```

---

## 📐 The 10 Test Adequacy Criteria

Adequacy criteria implemented in `mteval/metrics/`:

| Category | Metric | Formula Summary | Purpose / Intuition |
|:---|:---:|:---|:---|
| **Structural** | $C_{\text{stmt}}$ | $\frac{\vert\bigcup Lines(t)\vert}{N_{\text{lines}}}$ | Proportion of instrumented program statements executed. |
| **Structural** | $C_{\text{branch}}$ | $\frac{\vert\bigcup Branches(t)\vert}{N_{\text{branches}}}$ | Proportion of branch outcomes taken (NaN if the package has no branch data). |
| **Structural** | $C_{\text{func}}$ | $\frac{\vert\bigcup Functions(t)\vert}{N_{\text{functions}}}$ | Proportion of functions/procedures invoked. |
| **Metamorphic** | $C_{\text{diff}}$ | $\frac{\vert\bigcup (Cov(t_{\text{src}}) \oplus Cov(t_{\text{fol}}))\vert}{N_{\text{entities}}}$ | Differential XOR coverage: **mitigates Common Path Blindness**. |
| **Metamorphic** | $C_{\text{pair}}$ | $\frac{\vert\bigcup (Cov(t_{\text{src}}) \cap Cov(t_{\text{fol}}))\vert}{N_{\text{entities}}}$ | Joint co-execution of entities across both metamorphic arms. |
| **Metamorphic** | $C_{\text{sub}}$ | $\frac{1}{2}(C_{\text{diff}} + C_{\text{pair}})$ | Average of differential and pair coverage (as implemented; it does not use mutants). |
| **Baselines** | $C_{\text{gain}}$ | $\frac{\vert\bigcup (Cov(t_{\text{fol}}) \setminus Cov(t_{\text{src}}))\vert}{N_{\text{entities}}}$ | **Follow-up Code Coverage Gain** (`followup_gain`). |
| **Baselines** | $C_{\text{common}}$ | $\frac{\vert\bigcup (Cov(t_{\text{src}}) \cap Cov(t_{\text{fol}}))\vert}{N_{\text{entities}}}$ | **Common Path Coverage** (`cov_common`); identical to $C_{\text{pair}}$. |
| **Baselines** | $C_{\text{hit\_diff}}$ | $\frac{\vert\{e \mid b(t_{\text{src}}, e) \ne b(t_{\text{fol}}, e)\}\vert}{N_{\text{entities}}}$ | **Hit-Count Differential Coverage** (`mc_hit`); $b$ = log2 hit-count bucket. |
| **Baselines** | $C_{\text{random}}$ | $\frac{\vert T\vert}{N_{\text{pool}}}$ | Suite size over pool size (`random_baseline`); constant at a fixed suite size. |
| **Diversity** | $D_{\text{exec}}$ | mean / max of the per-element std. dev. of $\log_2(\text{hits}+1)$ | Spread of execution profiles across the suite. |
| **Diversity** | $D_{\text{dist}}$ | $\frac{2}{k(k-1)}\sum d(p_i, p_j)$, $d$ from `distances.npz` (coverage Jaccard) | Mean pairwise coverage distance. |
| **Diversity** | $D_{\text{info}}$ | $-\sum \pi(e) \log_2 \pi(e)$ | Shannon entropy of execution frequency across program entities. |
| **Composite** | $A_{\text{comp}}$ | $\frac{2\, C_{\text{diff}} D_{\text{info}}}{C_{\text{diff}} + D_{\text{info}}}$ | Harmonic mean of $C_{\text{diff}}$ and $D_{\text{info}}$. |
| **Novel Method**| $C_{\text{diff\_entropy}}$ | $C_{\text{diff}} \times (0.6 + 0.4 H_{\text{freq}})$ | **Differential Entropy Coverage** [★ Proposed Method]. |

For formal algebraic definitions and mathematical proofs, see [docs/METRICS.md](docs/METRICS.md).

---

## 🛡️ Quality Gate

`mteval/data_loader/quality.py` runs 14 checks (P1.1–P5.3): required files and schema, SHA-256 manifest, no empty
files, input files present, coverage/mutant/spectra consistency, distance-matrix invariants, real-defect URLs,
pre-sampled suites and a metric smoke test. **It checks structure, not provenance**: a dataset of random coverage and
random kills passes it. Treat `CERTIFIED_GOLD` as "well-formed", not as "measured". See
[docs/QUALITY_GATE.md](docs/QUALITY_GATE.md).

---

## 🔎 Data provenance

| Data | Must come from | Factory behaviour |
|:---|:---|:---|
| pairs, inputs, coverage, clean baseline | released kit (`pairs.json`, `elements.npz`, `clean.json`) | copied unchanged |
| kill matrix | executing every mutant on every pair (`./mc mutants`) | read from `MTEVAL_KILLS_<S>`; missing → build stops |
| real defects | replaying buggy and fixed builds | only replayed defects are listed; others go to `excluded_candidates` |
| outputs | measured program outputs | only the clean-baseline verdict is stored |

---

## 📂 Repository Structure

```
mteval/
├── mteval/
│   ├── cli.py                  # `mteval` command (dataset, evaluate, gatekeeper, metrics)
│   ├── core/subject.py         # Subject: loads a package and evaluates metrics
│   ├── data_loader/            # catalog.json, zenodo.py (download), quality.py (gate), cache, integrity
│   ├── telemetry/reader.py     # lazy reader of elements.npz (lines + hit buckets, branches, functions)
│   ├── metrics/                # coverage.py, differential.py, baselines.py, diversity.py, custom_divergence.py
│   ├── meta_analysis/          # correlations, DerSimonian-Laird, bootstrap, reporter
│   └── gatekeeper/             # CI acceptance checks
├── factory/                    # dataset builders, packaging and Zenodo upload
├── experiments/test_new_method.py  # metrics vs measured mutation score at fixed suite size
├── tests/
└── docs/
```

---

## 📚 Documentation Index

> The files in `docs/` were written for the packages built before 2026-11-22 and still contain their claims
> (CERTIFIED_GOLD, verified-defect counts, kill numbers). Where they disagree with this README, this README is current.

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

# 2. Evaluate metrics against the measured mutation score (fixed suite size)
python experiments/test_new_method.py --subject-dir ~/.cache/mteval/subjects/sqlite --subject-dir ~/.cache/mteval/subjects/duckdb

# 3. Check reproducibility manual
cat docs/REPRODUCIBILITY.md
```

---

## 📄 Citation

MTEval is not published yet. If you use the data, cite its sources:

- J. Ba, Y. Jiang, M. Rigger, *Metamorphic Coverage*, ISSTA 2026 (test pools, coverage and mutants of the large tier);
- M. Li, X. Yang, J. Liu, S. Yan, *Defect4MR*, Zenodo, [10.5281/zenodo.21203424](https://doi.org/10.5281/zenodo.21203424).

---

## 📜 License

This project is licensed under the Apache 2.0 License - see the [LICENSE](LICENSE) file for details.
