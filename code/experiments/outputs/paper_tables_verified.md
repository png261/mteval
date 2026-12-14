# Table 1: MTEval v1-preview benchmark subjects (killed = MR violation, raw kill matrix)

| Subject | Domain | Language | Total LOC | Test Pairs | Mutants (Killed) | Real Defects | Availability |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **SQLite Database Engine** | Dbms | c | 150,000 | 6,000 | 19,328 (960) | 0 | `v1-preview` |
| **DuckDB Columnar DBMS** | Dbms | C++ | 250,000 | 6,000 | 14,328 (940) | 0 | `v1-preview` |
| **Z3 SMT Solver** | Automated Reasoning / Smt | C++ | 450,000 | 3,000 | 6,628 (125) | 1 | `v1-preview` |
| **GNU Grep (CoREBench / Medium Tier)** | Text_Processing | c | 15,400 | 3,000 | 2,986 (368) | 1 | `v1-preview` |
| **TCAS (Siemens Benchmark Suite)** | Algorithmic | c | 173 | 4,089 | 87 (49) | 0 | `v1-preview` |
| **Schedule (Siemens Benchmark Suite)** | Algorithmic | c | 412 | 6,033 | 83 (49) | 9 | `v1-preview` |
| **Print Tokens (Siemens Suite)** | Algorithmic | c | 726 | 6,673 | 158 (72) | 7 | `v1-preview` |
| **Replace (Siemens Benchmark Suite)** | Algorithmic | c | 665 | 3,007 | 303 (121) | 0 | `v1-preview` |
| **Schedule2 (Siemens Benchmark Suite)** | Algorithmic | c | 374 | 6,176 | 124 (42) | 10 | `v1-preview` |
| **Print_Tokens2 (Siemens Benchmark Suite)** | Algorithmic | c | 570 | 6,651 | 157 (64) | 10 | `v1-preview` |
| **Totinfo (Siemens Benchmark Suite)** | Algorithmic | c | 406 | 1,463 | 221 (89) | 0 | `v1-preview` |
| **TOTAL** | — | — | **868,726** | **52,092** | **44,403 (2,879)** | — | — |

---

# Table 2: Defect4MR Noether Meta-Pattern Distribution

| Meta-Pattern | Physical / Mathematical Symmetry | Total Defects | Verified Full | Key Scientific Projects |
|:---|:---|:---:|:---:|:---|
| **`$m_mono$`** | Monotonicity & Order Bounds | **9** | 8 | Reference-LAPACK, SUNDIALS, SuiteSparse, Boost.Math |
| **`$m_conv$`** | Convergence Limit & Rates | **26** | 14 | PETSc, SUNDIALS, Trilinos, DeepXDE (PINNs), PocketFFT |
| **`$m_inv$`** | Invariance & Lie Conservation | **4** | 4 | flame/blis, GraphBLAS, SciPy.sparse |
| **`$m_adj$`** | Adjointness & Spectral Duality | **2** | 2 | OpenMathLib/OpenBLAS, Reference-LAPACK, MAGMA |
| **`$m_rev$`** | Reversibility & Round-Trip | **8** | 6 | FFTW3, vislearn/FrEIA, lammps, OrdinaryDiffEq.jl |
| **TOTAL** | **5 Fundamental Noether Symmetries** | **49** | **34** | **20 Premier Scientific Libraries** |

---

# Table 3: Test Adequacy Criteria Correlation with Fault Detection & Mutation Score

| Adequacy Criterion | Category | Spearman $\rho$ | Kendall $\tau$ | CPB Resilient (Bypasses Blindness) |
|:---|:---:|:---:|:---:|:---:|
| **`C_stmt`** | Structural | n/a | n/a | n/a |
| **`C_branch`** | Structural | n/a | n/a | n/a |
| **`C_common`** | Baseline | n/a | n/a | n/a |
| **`C_diff`** | Metamorphic | n/a | n/a | n/a |
| **`C_gain`** | Baseline | n/a | n/a | n/a |
| **`C_hit_diff`** | Baseline | n/a | n/a | n/a |
| **`C_random`** | Control | n/a | n/a | n/a |
| **`A_comp`** | Composite | n/a | n/a | n/a |
| **`C_diff_entropy`** | Novel Method | n/a | n/a | n/a |
