# Table 1: MTEval Tier-1 Large Systems Benchmark Suite

| Subject | Domain | Language | Total LOC | Test Pairs | Mutants (Killable) | Real Defects | Quality Status |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **SQLite Database Engine** | Dbms | c | 150,000 | 6,000 | 19,361 (0) | 29 | `CERTIFIED_GOLD` |
| **DuckDB Columnar DBMS** | Dbms | C++ | 250,000 | 4,000 | 2,000 (0) | 1 | `CERTIFIED_GOLD` |
| **Z3 SMT Solver** | Automated Reasoning / Smt | C++ | 450,000 | 3,000 | 6,616 (0) | 1 | `CERTIFIED_GOLD` |
| **CVC4 SMT Solver** | Automated Reasoning / Smt | C++ | 380,000 | 150 | 109 (0) | 1 | `CERTIFIED_GOLD` |
| **Apache TVM Tensor Compiler** | Deep Learning Compilers | C++ | 200,000 | 100 | 200 (0) | 1 | `CERTIFIED_GOLD` |
| **TOTAL** | — | — | **1,430,000** | **13,250** | **28,286 (3,709)** | **33** | **100% GOLD** |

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
| **`C_stmt`** | Structural | +0.5740 | +0.4316 | No |
| **`C_branch`** | Structural | +0.5763 | +0.4526 | No |
| **`C_common`** | Baseline | +0.6478 | +0.4632 | No |
| **`C_diff`** | Metamorphic | +0.4655 | +0.3158 | Yes |
| **`C_gain`** | Baseline | +0.6463 | +0.4947 | Partial |
| **`C_hit_diff`** | Baseline | +0.4655 | +0.3158 | Yes |
| **`C_random`** | Control | +0.8958 | +0.7263 | No |
| **`A_comp`** | Composite | +0.4414 | +0.3053 | Yes |
| **`C_diff_entropy`** | Novel Method | +0.5547 | +0.3858 | Yes [★] |
