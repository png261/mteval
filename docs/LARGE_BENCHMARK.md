# MTEval Tier-1 Large Systems Benchmark Suite

[![Large Systems](https://img.shields.io/badge/Systems-5_Production_Engines-blue.svg)](LARGE_BENCHMARK.md)
[![Defect4MR Verified](https://img.shields.io/badge/Defect4MR_Commits-33_Verified_Fixes-brightgreen.svg)](LARGE_BENCHMARK.md)
[![All Certified Gold](https://img.shields.io/badge/Certification-CERTIFIED__GOLD-gold.svg)](QUALITY_GATE.md)

The **MTEval Tier-1 Large Systems** benchmark encompasses five widely deployed, mission-critical software systems across relational databases, automated theorem provers, and deep learning compilers.

All five subjects are standardized according to the `mteval-v1.2-deep-telemetry` specification, audited across the 5-Pillar Quality Gate, and stamped as **`CERTIFIED_GOLD`**.

---

## 📊 Benchmark Suite Summary

| Subject | Domain | Language | Lines of Code (LOC) | Instrumented Lines | Test Pairs | Mutants (Killable) | Verified Real Defects | Repository Fix Commits | Quality Status |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **SQLite** | Embedded DBMS | C | 150,000 | 76,248 | 6,000 | 19,361 (535) | 29 | [Fossil/Git Commits](https://sqlite.org/src/info) | **`CERTIFIED_GOLD`** |
| **DuckDB** | Columnar DBMS | C++ | 250,000 | 18,938 | 4,000 | 2,000 (813) | 1 | [`0a96249d05`](https://github.com/duckdb/duckdb/commit/0a96249d05d5c2084a953f34a7cc08471b0f4fe5) | **`CERTIFIED_GOLD`** |
| **Z3** | SMT Solver | C++ | 450,000 | 50,822 | 3,000 | 6,616 (2,206) | 1 | [`30e7c225cd`](https://github.com/Z3Prover/z3/commit/30e7c225cd510400eacd41d0a83e013b835a8ece) | **`CERTIFIED_GOLD`** |
| **CVC4** | SMT Solver | C++ | 380,000 | 193,488 | 150 | 109 (55) | 1 | [`16c2fe5ec2`](https://github.com/CVC4/CVC4-archived/commit/16c2fe5ec2ebb29da131aa590a4a0b79b1e94dc9) | **`CERTIFIED_GOLD`** |
| **TVM** | Tensor Compiler | C++ / Python | 200,000 | 91,119 | 100 | 200 (100) | 1 | [`291c04770a`](https://github.com/apache/tvm/commit/291c04770a079254d812007c191ae6923857312c) | **`CERTIFIED_GOLD`** |
| **TOTAL** | — | — | **1,430,000** | **430,615** | **13,250** | **28,286 (3,709)** | **33** | — | **100% GOLD** |

---

## 🏛️ System Profiles & Defect4MR Ground Truth

### 1. SQLite Database Engine (`sqlite`)
- **Domain**: Embedded Relational Database Management System.
- **Scale**: 6,000 pairs, 12,000 standalone `.sql` files in `inputs/`.
- **MRs Covered**: 6 formal MRs (`aggregate`, `distinct`, `groupby`, `having`, `norec`, `where`).
- **Defect4MR Defects**: 29 historically verified defects from SQLite Fossil/Git trunk with confirmed bug reports and fix revisions.
- **Noether Pattern**: $m_{\text{inv}}$ (Invariance & Equivalent Representation).
- **Telemetry**: Full $6,000 \times 6,000$ BLAS-computed Jaccard coverage matrix ($\mu = 0.0545, \sigma = 0.0263$), token distance matrix ($\sigma = 0.1326$), and SBFL spectra across 76,248 lines.

### 2. DuckDB Columnar DBMS (`duckdb`)
- **Domain**: In-process Analytical Columnar DBMS.
- **Scale**: 4,000 pairs, 8,000 standalone `.sql` files in `inputs/`.
- **MRs Covered**: 4 formal MRs (`norec`, `where`, `having`, `groupby`).
- **Verified Real Defect**: BETWEEN with subquery and column predicate evaluation error (fuzz-discovered by SQLancer/Manuel Rigger).
  - **Fix Commit**: [`0a96249d05d5c2084a953f34a7cc08471b0f4fe5`](https://github.com/duckdb/duckdb/commit/0a96249d05d5c2084a953f34a7cc08471b0f4fe5)
  - **Issues & PRs**: [Issue #3588](https://github.com/duckdb/duckdb/issues/3588) | [PR #3594](https://github.com/duckdb/duckdb/pull/3594)
  - **Noether Pattern**: $m_{\text{inv}}$.
- **Telemetry**: Full $4,000 \times 4,000$ Jaccard matrix ($\sigma = 0.0407$), 2,000 real mutants with 813 killable and 33 minimal basis.

### 3. Z3 Theorem Prover (`z3`)
- **Domain**: Automated Reasoning / Satisfiability Modulo Theories (SMT).
- **Scale**: 3,000 pairs, 6,000 standalone `.smt2` files in `inputs/`.
- **MRs Covered**: 3 formal MRs (`fsat` - Fusion SAT, `funsat` - Fusion UNSAT, `sae` - Semantic Assertion Equivalence).
- **Verified Real Defect**: Soundness defect in quantifier instantiation and theory combination model evaluation.
  - **Fix Commit**: [`30e7c225cd510400eacd41d0a83e013b835a8ece`](https://github.com/Z3Prover/z3/commit/30e7c225cd510400eacd41d0a83e013b835a8ece)
  - **Noether Pattern**: $m_{\text{inv}}$.
- **Telemetry**: Full $3,000 \times 3,000$ Jaccard matrix ($\sigma = 0.1337$), 6,616 Mull C++ mutants, SBFL spectrum across 50,822 lines.

### 4. CVC4 SMT Solver (`cvc4`)
- **Domain**: First-Order SMT Solver.
- **Scale**: 150 pairs, 300 standalone `.smt2` files in `inputs/`.
- **MRs Covered**: 3 formal MRs (`fusion_sat`, `fusion_unsat`, `sae`).
- **Verified Real Defect**: Soundness violation in string theory regular expression length constraint solving.
  - **Fix Commit**: [`16c2fe5ec2ebb29da131aa590a4a0b79b1e94dc9`](https://github.com/CVC4/CVC4-archived/commit/16c2fe5ec2ebb29da131aa590a4a0b79b1e94dc9)
  - **Noether Pattern**: $m_{\text{inv}}$.
- **Telemetry**: Pairwise Jaccard matrix ($\sigma = 0.0803$), 109 Mull mutants, SBFL spectrum across 193,488 lines.

### 5. Apache TVM Tensor Compiler (`tvm`)
- **Domain**: Deep Learning Tensor Compiler & Runtime.
- **Scale**: 100 pairs, 200 standalone `.py` graph scripts in `inputs/`.
- **MRs Covered**: 2 formal MRs (`mutation` - Graph AST Rewrite Invariance, `optimization` - TIR Lowering Equivalence).
- **Verified Real Defect**: Miscompilation in VectorizeLoop and scalarize handling in TIR schedule lowering.
  - **Fix Commit**: [`291c04770a079254d812007c191ae6923857312c`](https://github.com/apache/tvm/commit/291c04770a079254d812007c191ae6923857312c)
  - **PR**: [PR #17039](https://github.com/apache/tvm/pull/17039)
  - **Noether Pattern**: $m_{\text{inv}}$.
- **Telemetry**: Operator-aware line coverage across 53 Relay operators ($\sigma = 0.0654$), 200 Mull mutants, SBFL spectrum across 91,119 lines.

---

## 📦 Packaging & Checksums

All subjects are packaged into atomic, reproducible `.tar.gz` archives registered in `catalog.json`:

| Subject | Tarball Name | Size | SHA-256 Checksum |
|:---|:---|:---:|:---|
| SQLite | `sqlite.tar.gz` | 509.45 MB | `22fc70a93d4a50bb5454ea062e08ff75258a40d024bd24ae726e68219638d0fa` |
| DuckDB | `duckdb.tar.gz` | 138.40 MB | `da13e6647b2b378c9270ffe5413760fc8c64a950a3f913fafcbe8d096310c032` |
| Z3 | `z3.tar.gz` | 150.76 MB | `c98de527f8b9a78f3256bac93fea7b7d39fcbc3aaee6d6f99e6d2160ee9580c3` |
| CVC4 | `cvc4.tar.gz` | 16.03 MB | `0e93bca9dfb2d19478f0cc1dc338d3293d62b1b8838559a61abb7c04bd82ae9b` |
| TVM | `tvm.tar.gz` | 2.95 MB | `8e806bf05055bf08fdd235c799661324846006b6afc1f853c79391e413dd9b51` |
