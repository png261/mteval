# MTEval: Benchmark and Evaluation Framework for Metamorphic Testing Adequacy Criteria

[![Release](https://img.shields.io/github/v/release/png261/mteval)](https://github.com/png261/mteval/releases/tag/v1.0)
[![Dataset DOI](https://img.shields.io/badge/Dataset_DOI-10.5281%2Fzenodo.24424157-blue.svg)](https://doi.org/10.5281/zenodo.24424157)
[![Tests](https://github.com/png261/mteval/actions/workflows/tests.yml/badge.svg)](https://github.com/png261/mteval/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://python.org)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-yellowgreen.svg)](LICENSE)

> **Official repository and research artifact** for the paper
> *"MTEval: Bộ benchmark đánh giá các tiêu chí đủ của kiểm thử biến hình với dữ liệu độ phủ và đột biến ở mức cặp test"* (Vietnamese; manuscript in preparation), by Nguyễn Hữu Phương, Nguyễn Khánh Chi, Dương Minh Đức,
> Vũ Thị Hạnh Trang, Nguyễn Đình Quang Anh, Nguyễn Đức Huy, Nguyễn Nho Quốc Việt and Huỳnh Quyết Thắng
> (School of Information and Communications Technology, Hanoi University of Science and Technology).
> The dataset is on Zenodo: [10.5281/zenodo.24424157](https://doi.org/10.5281/zenodo.24424157) (v1.0, CC-BY-4.0).
> This repository's [v1.0 release](https://github.com/png261/mteval/releases/tag/v1.0) is the code that goes with it.

---

## Overview

Metamorphic testing (MT) tests programs without a test oracle by checking a *metamorphic relation* (MR) between the
outputs of a source input and a follow-up input. Many adequacy criteria have been proposed for MT test suites, but they
were evaluated separately, mostly on small programs, without controlling suite size and without shared data.

MTEval provides:

- **A benchmark** of 11 C/C++ subjects in three scale tiers (SQLite, DuckDB and Z3; grep; seven SIR programs):
  metamorphic test pairs labelled with their MR, per-side coverage of each pair, and measured pair × mutant kill matrices.
- **71 registered adequacy metrics** (`mteval metrics`). Each one declares the paper it comes from and how it was
  checked, or that it is new to this project; see [docs/REGISTRY.md](docs/REGISTRY.md).
- **Meta-metrics and statistics** to score metrics against fault detection: Kendall/Spearman and size-controlled
  correlations, decision metrics, random-effects pooling across subjects, paired bootstrap and Holm correction.
- **A dataset audit** (`mteval dataset audit`) that reports hard errors and measured warnings instead of a pass/fail rating.

---

## Repository layout

| Path | Contents |
|:---|:---|
| `mteval/` | Python package: metrics, meta-metrics, inference, dataset audit and loader, runner, CLI |
| `experiments/` | Evaluation scripts; results go to `experiments/outputs/` |
| `tests/` | Test suite (`pytest`) |
| `docs/` | Protocol, metric registry, dataset spec, quality gate, reproducibility, dataset release notes |
| `tools/` | Maintainer scripts (publish, repro, docs generation) |
| `factory/release_v1/` | Build-server scripts that produced the v1 dataset packages (see its README) |

---

## Benchmark (dataset v1.0)

Zenodo record [`10.5281/zenodo.24424157`](https://doi.org/10.5281/zenodo.24424157), version `v1.0`, published
09/12/2026 under CC-BY-4.0: 11 subjects, 52,092 pairs (49,604 valid), 44,403 mutants. The MD5 and SHA-256 of every
package are in [`mteval/data/catalog.json`](mteval/data/catalog.json); the numbers below were counted from the packages.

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

> *Killed: mutants killed by at least one valid pair, crash cells included. The paper's ground truth leaves out crash cells and, for Z3, SAE pairs: SQLite 735, DuckDB 615, Z3 96 (the other subjects have no crash-only kills). CVC4 was withdrawn on 06/12/2026 (its 125 mutants are all in the command-line driver and none is killed on a valid pair); TVM, PostgreSQL and PocketFFT are not in the deposit. Run `mteval dataset audit` on a package before relying on its kill matrix (the DBMS subjects need `kill_matrix_strict` and `MS_mt_rel`).* For the per-check semantics see [docs/QUALITY_GATE.md](docs/QUALITY_GATE.md).

The record also carries `defect4mr_scientific.tar.gz`, a package in MTEval format built from Defect4MR (see below).
Release notes of the packages: [docs/release_v1/CHANGELOG.md](docs/release_v1/CHANGELOG.md); datasheet:
[docs/release_v1/DATASHEET.md](docs/release_v1/DATASHEET.md).

---

## Real defects: Defect4MR

[Defect4MR](https://doi.org/10.5281/zenodo.21203424) by Meng Li, Xiaohua Yang, Jie Liu and Shiyu Yan is a separate
benchmark of real defects in scientific-computing libraries; it is not part of the MTEval dataset. MTEval ships its
records in [`mteval/data/REAL_DEFECTS_49_MASTER.json`](mteval/data/REAL_DEFECTS_49_MASTER.json): 49 defects
(34 `verified_full`, 15 `candidate_full`) from 22 projects. The five pattern classes below are MTEval annotations,
not Defect4MR data.

| Pattern | Defects | `verified_full` | Projects |
|:---|:---:|:---:|:---|
| `m_conv` (convergence, limits and rates) | 26 | 14 | Castro, FFTW, SUNDIALS, MAGMA, PocketFFT, LAPACK, CuPy, DeepXDE, Eigen, PETSc, SciPy (stats), Trilinos |
| `m_mono` (monotonicity and order) | 9 | 8 | FFTW, SUNDIALS, PocketFFT, LAPACK, DataInterpolations.jl, CHOLMOD, Boost.Math, SciPy (stats) |
| `m_rev` (reversibility and round trip) | 8 | 6 | FFTW, LAMMPS, SUNDIALS, NumPy (fft), OrdinaryDiffEq.jl, FrEIA |
| `m_inv` (invariance and symmetry) | 4 | 4 | GraphBLAS, BLIS, SciPy (sparse) |
| `m_adj` (adjointness and duality) | 2 | 2 | OpenBLAS, LAPACK |
| **Total** | **49** | **34** | 22 projects |

`python experiments/run_defect4mr_evaluation.py --download` fetches Defect4MR v1.0.1, checks its checksum and runs the
kill-matrix metrics against its real-defect detection table
([experiments/outputs/defect4mr_evaluation.md](experiments/outputs/defect4mr_evaluation.md)).
`--tarball defect4mr_scientific.tar.gz` evaluates the MTEval-format package instead. Coverage-based metrics cannot be
evaluated on either: neither has per-test coverage. Details: [docs/DEFECT4MR_BENCHMARK.md](docs/DEFECT4MR_BENCHMARK.md).

---

## Getting started

Python 3.10, 3.11 or 3.12 on Linux or macOS. CI runs on Ubuntu.

```bash
git clone https://github.com/png261/mteval.git
cd mteval
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

pytest -q                                    # tests
ruff check mteval tests tools experiments    # lint
mypy                                         # type check
```

---

## Command line

```bash
mteval metrics                    # list the registered adequacy metrics
mteval dataset list               # subjects in the catalog and their cache status
mteval dataset download tcas      # download one package from Zenodo into ~/.cache/mteval/subjects/
mteval dataset download --tier small   # or a whole tier (large, medium, small)
mteval dataset verify tcas        # check the cached package against its MANIFEST.sha256
mteval dataset validate ~/.cache/mteval/subjects/tcas   # package layout
mteval dataset audit ~/.cache/mteval/subjects/tcas      # errors and measured warnings

# Score one metric on a random suite of k pairs (the subject must be downloaded first)
mteval evaluate --subject tcas --metric C_diff --suite-size 50 --seed 0
```

`mteval gatekeeper` checks measured statement and differential coverage against thresholds, for use in CI
(`mteval gatekeeper --help`).

---

## Python API

```python
import numpy as np
import mteval

subject = mteval.load_subject("tcas")          # downloads the package if it is not cached
print(subject)                                  # <Subject: tcas (MRs: 3, Mutants: 87, Telemetry: [...])>

suite = np.array([0, 1, 5, 12, 18, 24, 42])     # pair indices
print(subject.evaluate_metric("C_diff", suite))
scores = subject.evaluate_all_metrics(suite, metric_names=["C_stmt", "C_diff", "mc_hit"])
```

Without `metric_names`, `evaluate_all_metrics` runs every registered metric.

```python
from mteval.dataset.quality import audit_dataset

report = audit_dataset("/path/to/subject", live_exec_test=False)
for f in report.errors:      # hard defects: do not use the dataset
    print("ERROR", f.check_id, f.message)
for f in report.warnings:    # measured biases: read before trusting the kill matrix
    print("WARN ", f.check_id, f.message)
```

---

## Selected adequacy metrics

The registry has 71 metrics; [docs/REGISTRY.md](docs/REGISTRY.md) (generated from the code) is the authoritative list,
with each metric's source and fidelity. Some of them:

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

Definitions: [docs/METRICS.md](docs/METRICS.md).

---

## Dataset quality audit

`mteval dataset audit <subject>` produces a report instead of a rating:

- **Errors** (the dataset must not be used): missing files, SHA-256 mismatch, non-contiguous pair ids, missing input files, kill/crash indices outside the pair range, kills on a mutant no pair reached, kills on pairs that already fail on the unmutated program, inconsistent counts, coverage indices outside the declared universe.
- **Warnings** (measured, with numbers): crash-contaminated kills, mostly unreachable mutants, crash-dominated mutants, thin ground truth, common-path blindness, small coverage universe, MR imbalance, missing provenance.
- **Metrics**: every number behind a finding (kill rate, kill rate among reached mutants, strict kill count, ...).

The audit cannot prove that kills were really measured: self-consistent fabricated data passes the structural checks, so provenance is reported, not certified. See [docs/QUALITY_GATE.md](docs/QUALITY_GATE.md).

---

## Documentation

- [docs/DATASET_SPEC.md](docs/DATASET_SPEC.md) and [docs/PACKAGE_SCHEMA_v1.md](docs/PACKAGE_SCHEMA_v1.md): package layout and schema.
- [docs/QUALITY_GATE.md](docs/QUALITY_GATE.md): what the dataset audit checks.
- [docs/REGISTRY.md](docs/REGISTRY.md) and [docs/METRICS.md](docs/METRICS.md): metrics and their definitions.
- [docs/PROTOCOL.md](docs/PROTOCOL.md): evaluation protocol.
- [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md): how to rebuild and re-check the results.
- [docs/DEFECT4MR_BENCHMARK.md](docs/DEFECT4MR_BENCHMARK.md): the Defect4MR records.
- [docs/LARGE_BENCHMARK.md](docs/LARGE_BENCHMARK.md): SQLite and DuckDB profiles (figures from the earlier 2,000-mutant samples; the table above has the v1.0 numbers).

---

## Citation

Please cite the paper and the dataset. The paper is not published yet; this entry will get its venue or arXiv
identifier when it is. [CITATION.cff](CITATION.cff) has the same information (GitHub's "Cite this repository").

```bibtex
@unpublished{mteval2026paper,
  author = {Nguyễn Hữu Phương and Nguyễn Khánh Chi and Dương Minh Đức and Vũ Thị Hạnh Trang and
               Nguyễn Đình Quang Anh and Nguyễn Đức Huy and Nguyễn Nho Quốc Việt and Huỳnh Quyết Thắng},
  title  = {{MTEval}: Bộ benchmark đánh giá các tiêu chí đủ của kiểm thử biến hình với dữ liệu độ phủ và đột biến ở mức cặp test},
  note   = {Manuscript in preparation. Code: \url{https://github.com/png261/mteval}},
  year   = {2026}
}

@misc{mteval2026dataset,
  author    = {Nguyễn Hữu Phương and Nguyễn Khánh Chi and Dương Minh Đức and Vũ Thị Hạnh Trang and
               Nguyễn Đình Quang Anh and Nguyễn Đức Huy and Nguyễn Nho Quốc Việt and Huỳnh Quyết Thắng},
  title     = {{MTEval} v1: Metamorphic Test Pairs, Coverage and Mutant Kill Matrices},
  publisher = {Zenodo},
  version   = {v1.0},
  year      = {2026},
  doi       = {10.5281/zenodo.24424157},
  url       = {https://doi.org/10.5281/zenodo.24424157}
}
```

---

## License

Code: Apache-2.0 ([LICENSE](LICENSE)). Dataset: CC-BY-4.0 (Zenodo record).
