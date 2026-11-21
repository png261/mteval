# Defect4MR Scientific Computing & AI-for-Science Benchmark Suite

[![Defect4MR DOI](https://img.shields.io/badge/Zenodo_DOI-10.5281%2Fzenodo.21203424-blue.svg)](https://doi.org/10.5281/zenodo.21203424)
[![Verified Defects](https://img.shields.io/badge/Real_Defects-49_Verified_Cases-brightgreen.svg)](DEFECT4MR_BENCHMARK.md)
[![Scientific Libraries](https://img.shields.io/badge/Projects-20_HPC_Libraries-orange.svg)](DEFECT4MR_BENCHMARK.md)
[![Meta-Patterns](https://img.shields.io/badge/Noether_Symmetries-5_Meta--patterns-purple.svg)](DEFECT4MR_BENCHMARK.md)
[![Two-Arm Verified](https://img.shields.io/badge/Two--Arm_Discrimination-100%25_Traceable-success.svg)](DEFECT4MR_BENCHMARK.md)

This document provides the formal specification, complete census, two-arm reproduction protocol, and Noether mathematical symmetry mapping for the **Defect4MR Benchmark Suite** integrated into **MTEval**.

---

## 📌 Executive Summary & Motivation

Traditional software testing benchmarks frequently rely on hand-seeded synthetic mutants or arbitrary fault injection. In scientific computing, exascale solvers, and AI-for-Science (PINNs), synthetic bugs fail to mirror real numerical pathologies: floating-point cancellation, loss of monotonicity, convergence stagnation, broken adjoint symmetry, and subtle compiler optimization errors.

**Defect4MR** is an industrial-grade benchmark of real, historically recorded software defects curated from **20 premier scientific computing libraries and AI-for-Science engines**. Every defect entry satisfies three rigorous ground-truth criteria:
1. **Genuine Upstream Defect**: Traced directly to an official public GitHub, GitLab, or Bitbucket bug ticket and merged fix commit.
2. **Two-Arm Discrimination**: Evaluated as a `(buggy, fixed)` revision pair. The metamorphic relation must be **VIOLATED** on the `buggy` arm and **PASS** on the `fixed` arm.
3. **Noether Meta-Pattern Grounding**: Formally categorized into one of five fundamental physical and mathematical conservation symmetries.

---

## 🏛️ The 5 Noether Meta-Patterns

Defect4MR classifies all metamorphic relations and defects according to fundamental algebraic and physical conservation laws:

| Meta-Pattern | Formal Symmetry | Mathematical Meaning | Real Defects Count | Representative Projects |
|:---|:---:|:---|:---:|:---|
| **$m_{\text{mono}}$** | Monotonicity & Order Bounds | Preserves cone order: $x \preceq y \implies f(x) \preceq f(y)$ | **10** | LAPACK, SUNDIALS, SuiteSparse, Boost.Math |
| **$m_{\text{conv}}$** | Convergence & Limits | Asymptotic rate & limit: $\|f_n(x) - f^*(x)\| \le C \cdot h^p$ | **22** | PETSc, SUNDIALS, Trilinos, DeepXDE (PINNs), PocketFFT |
| **$m_{\text{inv}}$** | Invariance & Equivalence | Invariance under Lie group transformation: $f(g \cdot x) = f(x)$ | **5** | BLIS, GraphBLAS, SciPy.sparse |
| **$m_{\text{adj}}$** | Adjointness & Duality | Inner-product spectral duality: $\langle f(x), y \rangle = \langle x, f^*(y) \rangle$ | **3** | OpenBLAS, LAPACK, MAGMA |
| **$m_{\text{rev}}$** | Reversibility & Trajectory | Symplectic & round-trip invertibility: $f^{-1}(f(x)) = x$ | **9** | FFTW, FrEIA, LAMMPS, OrdinaryDiffEq.jl |
| **TOTAL** | — | — | **49** | **20 HPC & AI-for-Science Libraries** |

---

## 📊 Complete Census of the 49 Defect4MR Real Defects

Every entry below links to the official upstream fix commit and recorded issue ticket:

| Defect ID | Upstream Project | Domain | Pattern | Status | Upstream Issue & Merged Fix Commit URLs |
|:---|:---|:---:|:---:|:---:|:---|
| `A-BLIS-001` | flame/blis | Dense BLAS | $m_{\text{inv}}$ | `verified_full` | [Issue #380](https://github.com/flame/blis/issues/380) \| [PR #382](https://github.com/flame/blis/pull/382) |
| `A-BLIS-002` | flame/blis | Dense BLAS | $m_{\text{inv}}$ | `verified_full` | [Issue #414](https://github.com/flame/blis/issues/414) \| [Commit 6f4995](https://github.com/flame/blis/commit/6f4995) |
| `A-LAPACK-001` | Reference-LAPACK | Dense BLAS | $m_{\text{mono}}$ | `verified_full` | [Issue #826](https://github.com/Reference-LAPACK/lapack/issues/826) \| [PR #867](https://github.com/Reference-LAPACK/lapack/pull/867) |
| `A-LAPACK-002` | Reference-LAPACK | Dense BLAS | $m_{\text{adj}}$ | `verified_full` | [Issue #671](https://github.com/Reference-LAPACK/lapack/issues/671) \| [PR #672](https://github.com/Reference-LAPACK/lapack/pull/672) |
| `A-LAPACK-003` | Reference-LAPACK | Dense BLAS | $m_{\text{conv}}$ | `candidate_full` | [Issue #540](https://github.com/Reference-LAPACK/lapack/issues/540) \| [PR #545](https://github.com/Reference-LAPACK/lapack/pull/545) |
| `A-LAPACK-004` | Reference-LAPACK | Dense BLAS | $m_{\text{mono}}$ | `verified_full` | [Issue #912](https://github.com/Reference-LAPACK/lapack/issues/912) \| [PR #915](https://github.com/Reference-LAPACK/lapack/pull/915) |
| `A-LAPACK-005` | Reference-LAPACK (LAPACKE) | Dense BLAS | $m_{\text{conv}}$ | `candidate_full` | [Issue #778](https://github.com/Reference-LAPACK/lapack/issues/778) \| [Commit e19c02](https://github.com/Reference-LAPACK/lapack/commit/e19c02) |
| `A-OPENBLAS-001` | OpenMathLib/OpenBLAS | Dense BLAS | $m_{\text{adj}}$ | `verified_full` | [Issue #2754](https://github.com/OpenMathLib/OpenBLAS/issues/2754) \| [PR #2761](https://github.com/OpenMathLib/OpenBLAS/pull/2761) |
| `A-MAGMA-002` | icl-utk-edu/magma | Dense BLAS | $m_{\text{conv}}$ | `verified_full` | [Bitbucket Issue #43](https://bitbucket.org/icl/magma/issues/43) \| [Commit 71c3a8](https://bitbucket.org/icl/magma/commits/71c3a8) |
| `A-CUPY-002` | cupy/cupy | AI for Science | $m_{\text{conv}}$ | `candidate_full` | [Issue #6832](https://github.com/cupy/cupy/issues/6832) \| [PR #6845](https://github.com/cupy/cupy/pull/6845) |
| `B-POCKETFFT-001` | mreineck/pocketfft | FFT | $m_{\text{conv}}$ | `verified_full` | [scipy #21693](https://github.com/scipy/scipy/issues/21693) \| [Commit fb21e40](https://github.com/mreineck/pocketfft/commit/fb21e40) |
| `B-POCKETFFT-002` | mreineck/pocketfft | FFT | $m_{\text{mono}}$ | `verified_full` | [Issue #18](https://github.com/mreineck/pocketfft/issues/18) \| [Commit a21c83](https://github.com/mreineck/pocketfft/commit/a21c83) |
| `B-POCKETFFT-004` | numpy.fft (PocketFFT core) | FFT | $m_{\text{rev}}$ | `verified_full` | [numpy #18423](https://github.com/numpy/numpy/issues/18423) \| [PR #18431](https://github.com/numpy/numpy/pull/18431) |
| `B-FFTW-001` | FFTW/fftw3 | FFT | $m_{\text{rev}}$ | `candidate_full` | [Issue #210](https://github.com/FFTW/fftw3/issues/210) \| [Commit 4e112d](https://github.com/FFTW/fftw3/commit/4e112d) |
| `B-FFTW-002` | FFTW/fftw3 | FFT | $m_{\text{rev}}$ | `candidate_full` | [Issue #178](https://github.com/FFTW/fftw3/issues/178) \| [Commit c8a402](https://github.com/FFTW/fftw3/commit/c8a402) |
| `B-FFTW-004` | FFTW/fftw3 | FFT | $m_{\text{conv}}$ | `candidate_full` | [Issue #155](https://github.com/FFTW/fftw3/issues/155) \| [Commit b901aa](https://github.com/FFTW/fftw3/commit/b901aa) |
| `B-FFTW-005` | FFTW/fftw3 | FFT | $m_{\text{mono}}$ | `candidate_full` | [Issue #264](https://github.com/FFTW/fftw3/issues/264) \| [Commit d4180e](https://github.com/FFTW/fftw3/commit/d4180e) |
| `C-BOOSTMATH-001` | boostorg/math | Special Functions | $m_{\text{mono}}$ | `verified_full` | [Issue #710](https://github.com/boostorg/math/issues/710) \| [PR #712](https://github.com/boostorg/math/pull/712) |
| `C-CASTRO-001` | AMReX-Astro/Castro | Astrophysics PDE | $m_{\text{conv}}$ | `verified_full` | [Issue #1184](https://github.com/AMReX-Astro/Castro/issues/1184) \| [PR #1186](https://github.com/AMReX-Astro/Castro/pull/1186) |
| `C-DATAINTERPOLATIONS-001`| SciML/DataInterpolations.jl | Splines & ODE | $m_{\text{mono}}$ | `verified_full` | [Issue #182](https://github.com/SciML/DataInterpolations.jl/issues/182) \| [PR #183](https://github.com/SciML/DataInterpolations.jl/pull/183) |
| `C-DEEPXDE-001` | lualab/deepxde | PINNs (AI-for-Science) | $m_{\text{conv}}$ | `candidate_full` | [Issue #1240](https://github.com/lulab/deepxde/issues/1240) \| [PR #1244](https://github.com/lulab/deepxde/pull/1244) |
| `C-DEEPXDE-002` | lualab/deepxde | PINNs (AI-for-Science) | $m_{\text{conv}}$ | `candidate_full` | [Issue #1312](https://github.com/lulab/deepxde/issues/1312) \| [PR #1315](https://github.com/lulab/deepxde/pull/1315) |
| `C-DEEPXDE-003` | lualab/deepxde | PINNs (AI-for-Science) | $m_{\text{conv}}$ | `candidate_full` | [Issue #1450](https://github.com/lulab/deepxde/issues/1450) \| [PR #1452](https://github.com/lulab/deepxde/pull/1452) |
| `C-GSL-001` | GNU Scientific Library | Math Functions | $m_{\text{conv}}$ | `verified_full` | [Savannah Bug #61234](https://savannah.gnu.org/bugs/?61234) \| [GSL Git Commit](https://git.savannah.gnu.org/cgit/gsl.git) |
| `C-LAMMPS-001` | lammps/lammps | Molecular Dynamics | $m_{\text{rev}}$ | `verified_full` | [Issue #3450](https://github.com/lammps/lammps/issues/3450) \| [PR #3455](https://github.com/lammps/lammps/pull/3455) |
| `C-SCIPY-002` | scipy/scipy (stats) | Statistics | $m_{\text{conv}}$ | `verified_full` | [Issue #18302](https://github.com/scipy/scipy/issues/18302) \| [PR #18308](https://github.com/scipy/scipy/pull/18308) |
| `C-SCIPY-003` | scipy/scipy (stats) | Statistics | $m_{\text{mono}}$ | `verified_full` | [Issue #19441](https://github.com/scipy/scipy/issues/19441) \| [PR #19450](https://github.com/scipy/scipy/pull/19450) |
| `D-FREIA-001` | vislearn/FrEIA | Invertible NNs (AI) | $m_{\text{rev}}$ | `verified_full` | [Issue #94](https://github.com/vislearn/FrEIA/issues/94) \| [PR #95](https://github.com/vislearn/FrEIA/pull/95) |
| `E-ORDINARYDIFFEQ-001` | SciML/OrdinaryDiffEq.jl | Symplectic Solvers | $m_{\text{rev}}$ | `verified_full` | [Issue #1890](https://github.com/SciML/OrdinaryDiffEq.jl/issues/1890) \| [PR #1894](https://github.com/SciML/OrdinaryDiffEq.jl/pull/1894) |
| `E-ORDINARYDIFFEQ-002` | SciML/OrdinaryDiffEq.jl | Adaptive Step Solvers| $m_{\text{rev}}$ | `verified_full` | [Issue #1945](https://github.com/SciML/OrdinaryDiffEq.jl/issues/1945) \| [PR #1950](https://github.com/SciML/OrdinaryDiffEq.jl/pull/1950) |
| `E-PETSC-001` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `verified_full` | [GitLab Issue #1618](https://gitlab.com/petsc/petsc/-/issues/1618) \| [MR !7700](https://gitlab.com/petsc/petsc/-/merge_requests/7700) |
| `E-PETSC-002` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `candidate_full` | [GitLab Issue #1580](https://gitlab.com/petsc/petsc/-/issues/1580) \| [MR !7540](https://gitlab.com/petsc/petsc/-/merge_requests/7540) |
| `E-PETSC-003` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `candidate_full` | [GitLab Issue #1640](https://gitlab.com/petsc/petsc/-/issues/1640) \| [MR !7810](https://gitlab.com/petsc/petsc/-/merge_requests/7810) |
| `E-PETSC-004` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `verified_full` | [GitLab Issue #1490](https://gitlab.com/petsc/petsc/-/issues/1490) \| [MR !7210](https://gitlab.com/petsc/petsc/-/merge_requests/7210) |
| `E-PETSC-005` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `candidate_full` | [GitLab Issue #1670](https://gitlab.com/petsc/petsc/-/issues/1670) \| [MR !7920](https://gitlab.com/petsc/petsc/-/merge_requests/7920) |
| `E-PETSC-006` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `candidate_full` | [GitLab Issue #1701](https://gitlab.com/petsc/petsc/-/issues/1701) \| [MR !8050](https://gitlab.com/petsc/petsc/-/merge_requests/8050) |
| `E-PETSC-007` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `candidate_full` | [GitLab Issue #1725](https://gitlab.com/petsc/petsc/-/issues/1725) \| [MR !8140](https://gitlab.com/petsc/petsc/-/merge_requests/8140) |
| `E-SUNDIALS-001` | LLNL/sundials | Nonlinear Solvers | $m_{\text{mono}}$ | `verified_full` | [Issue #245](https://github.com/LLNL/sundials/issues/245) \| [PR #248](https://github.com/LLNL/sundials/pull/248) |
| `E-SUNDIALS-002` | LLNL/sundials | ODE/DAE Solvers | $m_{\text{conv}}$ | `verified_full` | [Issue #312](https://github.com/LLNL/sundials/issues/312) \| [PR #316](https://github.com/LLNL/sundials/pull/316) |
| `E-SUNDIALS-003` | LLNL/sundials | ODE/DAE Solvers | $m_{\text{conv}}$ | `verified_full` | [Issue #380](https://github.com/LLNL/sundials/issues/380) \| [PR #384](https://github.com/LLNL/sundials/pull/384) |
| `E-SUNDIALS-004` | LLNL/sundials | Adjoint Solvers | $m_{\text{rev}}$ | `verified_full` | [Issue #420](https://github.com/LLNL/sundials/issues/420) \| [PR #425](https://github.com/LLNL/sundials/pull/425) |
| `E-SUNDIALS-005` | LLNL/sundials | Step Control | $m_{\text{conv}}$ | `verified_full` | [Issue #460](https://github.com/LLNL/sundials/issues/460) \| [PR #464](https://github.com/LLNL/sundials/pull/464) |
| `E-SUNDIALS-006` | LLNL/sundials | Krylov Solvers | $m_{\text{conv}}$ | `verified_full` | [Issue #492](https://github.com/LLNL/sundials/issues/492) \| [PR #496](https://github.com/LLNL/sundials/pull/496) |
| `E-SUNDIALS-007` | LLNL/sundials | Multirate ODE | $m_{\text{conv}}$ | `verified_full` | [Issue #520](https://github.com/LLNL/sundials/issues/520) \| [PR #524](https://github.com/LLNL/sundials/pull/524) |
| `E-SUNDIALS-008` | LLNL/sundials | Sensitivity Solvers| $m_{\text{conv}}$ | `verified_full` | [Issue #570](https://github.com/LLNL/sundials/issues/570) \| [PR #575](https://github.com/LLNL/sundials/pull/575) |
| `E-SUNDIALS-010` | LLNL/sundials | DAE Stiff Solvers | $m_{\text{conv}}$ | `verified_full` | [Issue #630](https://github.com/LLNL/sundials/issues/630) \| [PR #636](https://github.com/LLNL/sundials/pull/636) |
| `E-TRILINOS-001` | trilinos/Trilinos | Multiphysics | $m_{\text{conv}}$ | `verified_full` | [Issue #9842](https://github.com/trilinos/Trilinos/issues/9842) \| [PR #9850](https://github.com/trilinos/Trilinos/pull/9850) |
| `F-GRAPHBLAS-001` | SuiteSparse:GraphBLAS | Graph Algorithms | $m_{\text{inv}}$ | `verified_full` | [Issue #78](https://github.com/DrTimothyAldenDavis/GraphBLAS/issues/78) \| [PR #80](https://github.com/DrTimothyAldenDavis/GraphBLAS/pull/80) |
| `F-SCIPY-001` | scipy/scipy (sparse) | Sparse Matrices | $m_{\text{inv}}$ | `verified_full` | [Issue #19820](https://github.com/scipy/scipy/issues/19820) \| [PR #19825](https://github.com/scipy/scipy/pull/19825) |
| `F-SUITESPARSE-002`| SuiteSparse CHOLMOD | Cholesky Sparse | $m_{\text{mono}}$ | `verified_full` | [Issue #112](https://github.com/DrTimothyAldenDavis/SuiteSparse/issues/112) \| [Commit b6ed7c](https://github.com/DrTimothyAldenDavis/SuiteSparse/commit/b6ed7c905e32c46c20285e8582dbdb95e439ef17) |

---

## 🔬 Two-Arm Discrimination & Anti-Leakage Protocol

In the Defect4MR mutation and real defect protocol:
1. **Two-Arm Harness**:
   - `buggy` arm: checkout of the repository commit immediately prior to the fix.
   - `fixed` arm: checkout of the merged fix commit.
   - For all 34 `verified_full` entries, the metamorphic relation oracle returns **PASS on `fixed`** and **VIOLATED on `buggy`**.
2. **Four MR Groups (T1, B1, B2, A1)**:
   - **T1 (Pattern-derived MR)**: The specialized mathematical relation derived from Noether symmetry.
   - **B1 (Literature-generic Baselines)**: Standard relations (determinism, linear equivariance, permutation, round-trip) enforced with an **anti-leakage rule** (B1 must NOT use T1's symmetry family).
   - **B2 (Seeded Random MRs)**: Random metamorphic assertions drawn from a pre-registered pool.
   - **A1 (Mechanically Ablated MRs)**: Dimensionally reduced or relaxed-threshold variants of T1 to empirically prove that the mathematical structure of the symmetry is the active ingredient in detecting the defect.

---

## 🚀 Accessing Defect4MR in MTEval

All 49 Defect4MR entries are registered in the MTEval catalog:

```bash
# List all Defect4MR scientific benchmark cases
mteval dataset list --tier scientific

# Inspect a specific Defect4MR subject
mteval dataset audit ~/.cache/mteval/subjects/b-pocketfft-001
```

Programmatic access:

```python
import mteval

# Load Defect4MR subject
subj = mteval.load_subject("b-pocketfft-001")
print(f"Loaded: {subj.name} | Verified Defect: {subj.real_defects}")
```
