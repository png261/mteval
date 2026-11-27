# Defect4MR Scientific Computing & AI-for-Science Benchmark Suite

> **Source and credit.** All defect records come from *Defect4MR* by Meng Li, Xiaohua Yang, Jie Liu and Shiyu Yan
> ([10.5281/zenodo.21203424](https://doi.org/10.5281/zenodo.21203424), CC-BY-4.0 / Apache-2.0): 34 `verified_full` and
> 15 `candidate_full` records. Noether patterns and `cdiff_sensitive` flags are MTEval annotations, not Defect4MR data.

[![Defect4MR DOI](https://img.shields.io/badge/Zenodo_DOI-10.5281%2Fzenodo.21203424-blue.svg)](https://doi.org/10.5281/zenodo.21203424)
[![Verified Defects](https://img.shields.io/badge/Real_Defects-49_Cases_34_Verified-brightgreen.svg)](DEFECT4MR_BENCHMARK.md)
[![Scientific Libraries](https://img.shields.io/badge/Projects-22_HPC_Libraries-orange.svg)](DEFECT4MR_BENCHMARK.md)
[![Meta-Patterns](https://img.shields.io/badge/Noether_Symmetries-5_Meta--patterns-purple.svg)](DEFECT4MR_BENCHMARK.md)
[![Two-Arm Verified](https://img.shields.io/badge/Two--Arm_Discrimination-100%25_Traceable-success.svg)](DEFECT4MR_BENCHMARK.md)

This document provides the formal specification, complete census, two-arm reproduction protocol, and Noether mathematical symmetry mapping for the **Defect4MR Benchmark Suite** integrated into **MTEval**.

---

## 📌 Executive Summary & Motivation

Traditional software testing benchmarks frequently rely on hand-seeded synthetic mutants or arbitrary fault injection. In scientific computing, exascale solvers, and AI-for-Science (PINNs), synthetic bugs fail to mirror real numerical pathologies: floating-point cancellation, loss of monotonicity, convergence stagnation, broken adjoint symmetry, and subtle compiler optimization errors.

**Defect4MR** is an industrial-grade benchmark of real, historically recorded software defects curated from **22 premier scientific computing libraries and AI-for-Science engines**. Every defect entry satisfies three rigorous ground-truth criteria:
1. **Genuine Upstream Defect**: Traced directly to an official public GitHub, GitLab, or Bitbucket bug ticket and merged fix commit.
2. **Two-Arm Discrimination**: Evaluated as a `(buggy, fixed)` revision pair. The metamorphic relation must be **VIOLATED** on the `buggy` arm and **PASS** on the `fixed` arm.
3. **Noether Meta-Pattern Grounding**: Formally categorized into one of five fundamental physical and mathematical conservation symmetries.

---

## 🏛️ The 5 Noether Meta-Patterns

Defect4MR classifies all metamorphic relations and defects according to fundamental algebraic and physical conservation laws:

| Meta-Pattern | Formal Symmetry | Mathematical Meaning | Real Defects Count | Representative Projects |
|:---|:---:|:---|:---:|:---|
| **$m_{\text{mono}}$** | Monotonicity & Order Bounds | Preserves cone order: $x \preceq y \implies f(x) \preceq f(y)$ | **9** | LAPACK, SUNDIALS, SuiteSparse, Boost.Math |
| **$m_{\text{conv}}$** | Convergence & Limits | Asymptotic rate & limit: $\|f_n(x) - f^*(x)\| \le C \cdot h^p$ | **26** | PETSc, SUNDIALS, Trilinos, DeepXDE (PINNs), PocketFFT |
| **$m_{\text{inv}}$** | Invariance & Equivalence | Invariance under Lie group transformation: $f(g \cdot x) = f(x)$ | **4** | BLIS, GraphBLAS, SciPy.sparse |
| **$m_{\text{adj}}$** | Adjointness & Duality | Inner-product spectral duality: $\langle f(x), y \rangle = \langle x, f^*(y) \rangle$ | **2** | OpenBLAS, LAPACK, MAGMA |
| **$m_{\text{rev}}$** | Reversibility & Trajectory | Symplectic & round-trip invertibility: $f^{-1}(f(x)) = x$ | **8** | FFTW, FrEIA, LAMMPS, OrdinaryDiffEq.jl |
| **TOTAL** | — | — | **49** | **22 HPC & AI-for-Science Libraries** |

---

## 📊 Complete Census of the 49 Defect4MR Real Defects

Every link below resolves upstream (checked by `tools/repro/verify_real_defects.py --online`); the table is derived from `mteval/data/REAL_DEFECTS_49_MASTER.json`:

| Defect ID | Upstream Project | Domain | Pattern | Status | Upstream Issue & Merged Fix Commit URLs |
|:---|:---|:---:|:---:|:---:|:---|
| `A-BLIS-001` | flame/blis | Dense BLAS | $m_{\text{inv}}$ | `verified_full` | [Issue #380](https://github.com/flame/blis/issues/380) \| [PR #382](https://github.com/flame/blis/pull/382) |
| `A-BLIS-002` | flame/blis | Dense BLAS | $m_{\text{inv}}$ | `verified_full` | [Issue #828](https://github.com/flame/blis/issues/828) \| [Issue #829](https://github.com/flame/blis/issues/829) \| [PR #830](https://github.com/flame/blis/pull/830) |
| `A-LAPACK-001` | Reference-LAPACK | Dense BLAS | $m_{\text{mono}}$ | `verified_full` | [Issue #826](https://github.com/Reference-LAPACK/lapack/issues/826) \| [Issue #983](https://github.com/JuliaLang/LinearAlgebra.jl/issues/983) \| [PR #867](https://github.com/Reference-LAPACK/lapack/pull/867) |
| `A-LAPACK-002` | Reference-LAPACK | Dense BLAS | $m_{\text{adj}}$ | `verified_full` | [Issue #379](https://github.com/Reference-LAPACK/lapack/issues/379) \| [Commit 9b24dee](https://github.com/Reference-LAPACK/lapack/commit/9b24dee) |
| `A-LAPACK-003` | Reference-LAPACK | Dense BLAS | $m_{\text{conv}}$ | `candidate_full` | [Issue #151](https://github.com/Reference-LAPACK/lapack/issues/151) |
| `A-LAPACK-004` | Reference-LAPACK | Dense BLAS | $m_{\text{mono}}$ | `verified_full` | [Commit 6d3c6b3](https://github.com/Reference-LAPACK/lapack/commit/6d3c6b3d719c4fa38f8321e398a8ab142c124f22) |
| `A-LAPACK-005` | Reference-LAPACK (LAPACKE) | Dense BLAS | $m_{\text{conv}}$ | `candidate_full` | [Issue #729](https://github.com/Reference-LAPACK/lapack/issues/729) |
| `A-OPENBLAS-001` | OpenMathLib/OpenBLAS | Dense BLAS | $m_{\text{adj}}$ | `verified_full` | [Issue #5811](https://github.com/OpenMathLib/OpenBLAS/issues/5811) \| [PR #5815](https://github.com/OpenMathLib/OpenBLAS/pull/5815) \| [Commit 70a5a53](https://github.com/OpenMathLib/OpenBLAS/commit/70a5a5374743ec985ccd38fe81a442951ba76e07) |
| `A-MAGMA-002` | icl-utk-edu/magma | Dense BLAS | $m_{\text{conv}}$ | `verified_full` | [Commit 34fa851](https://github.com/icl-utk-edu/magma/commit/34fa851b5729fac855acb0ed09e4d2a5193eba9d) \| [Commit 55c5b2b](https://github.com/icl-utk-edu/magma/commit/55c5b2b38f67897e8ca2f58ba46b7c4982cd4105) |
| `A-CUPY-002` | cupy/cupy | AI for Science | $m_{\text{conv}}$ | `candidate_full` | [Issue #6446](https://github.com/cupy/cupy/issues/6446) \| [Issue #7495](https://github.com/cupy/cupy/issues/7495) \| [Issue #8486](https://github.com/cupy/cupy/issues/8486) |
| `B-POCKETFFT-001` | mreineck/pocketfft | FFT | $m_{\text{conv}}$ | `verified_full` | [Issue #21693](https://github.com/scipy/scipy/issues/21693) \| [Commit fb21e40](https://github.com/mreineck/pocketfft/commit/fb21e40) \| [Commit ecd78ca](https://github.com/mreineck/pocketfft/commit/ecd78ca) |
| `B-POCKETFFT-002` | mreineck/pocketfft | FFT | $m_{\text{mono}}$ | `verified_full` | [Issue #15](https://github.com/mreineck/pocketfft/issues/15) \| [Commit 3de1740](https://github.com/mreineck/pocketfft/commit/3de1740) |
| `B-POCKETFFT-004` | numpy.fft (PocketFFT core) | FFT | $m_{\text{rev}}$ | `verified_full` | [Issue #25679](https://github.com/numpy/numpy/issues/25679) \| [Issue #25661](https://github.com/numpy/numpy/issues/25661) \| [PR #25668](https://github.com/numpy/numpy/pull/25668) |
| `B-FFTW-001` | FFTW/fftw3 | FFT | $m_{\text{rev}}$ | `candidate_full` | [Issue #20](https://github.com/FFTW/fftw3/issues/20) |
| `B-FFTW-002` | FFTW/fftw3 | FFT | $m_{\text{rev}}$ | `candidate_full` | [Issue #294](https://github.com/FFTW/fftw3/issues/294) |
| `B-FFTW-004` | FFTW/fftw3 | FFT | $m_{\text{conv}}$ | `candidate_full` | [Issue #328](https://github.com/FFTW/fftw3/issues/328) |
| `B-FFTW-005` | FFTW/fftw3 | FFT | $m_{\text{mono}}$ | `candidate_full` | [Issue #174](https://github.com/FFTW/fftw3/issues/174) |
| `C-BOOSTMATH-001` | boostorg/math | Special Functions | $m_{\text{mono}}$ | `verified_full` | [Issue #184](https://github.com/boostorg/math/issues/184) \| [PR #1080](https://github.com/boostorg/math/pull/1080) |
| `C-CASTRO-001` | AMReX-Astro/Castro | Astrophysics PDE | $m_{\text{conv}}$ | `verified_full` | [Issue #3259](https://github.com/AMReX-Astro/Castro/issues/3259) |
| `C-DATAINTERPOLATIONS-001` | SciML/DataInterpolations.jl | Splines & ODE | $m_{\text{mono}}$ | `verified_full` | [Issue #415](https://github.com/SciML/DataInterpolations.jl/issues/415) \| [PR #416](https://github.com/SciML/DataInterpolations.jl/pull/416) \| [Commit 73ea895](https://github.com/SciML/DataInterpolations.jl/commit/73ea895598a37c915baff1d66680f6dc298ca0f1) |
| `C-DEEPXDE-001` | lululxvi/deepxde | PINNs (AI-for-Science) | $m_{\text{conv}}$ | `candidate_full` | [Issue #2071](https://github.com/lululxvi/deepxde/issues/2071) |
| `C-DEEPXDE-002` | lululxvi/deepxde | PINNs (AI-for-Science) | $m_{\text{conv}}$ | `candidate_full` | [Issue #2073](https://github.com/lululxvi/deepxde/issues/2073) |
| `C-DEEPXDE-003` | lululxvi/deepxde | PINNs (AI-for-Science) | $m_{\text{conv}}$ | `candidate_full` | [Issue #2074](https://github.com/lululxvi/deepxde/issues/2074) \| [Issue #2073](https://github.com/lululxvi/deepxde/issues/2073) |
| `C-LAMMPS-001` | lammps/lammps | Molecular Dynamics | $m_{\text{rev}}$ | `verified_full` | [PR #4781](https://github.com/lammps/lammps/pull/4781) |
| `C-SCIPY-002` | scipy/scipy (stats) | Statistics | $m_{\text{conv}}$ | `verified_full` | [Issue #11186](https://github.com/scipy/scipy/issues/11186) \| [PR #12640](https://github.com/scipy/scipy/pull/12640) |
| `C-SCIPY-003` | scipy/scipy (stats) | Statistics | $m_{\text{mono}}$ | `verified_full` | [Issue #8692](https://github.com/scipy/scipy/issues/8692) \| [PR #10091](https://github.com/scipy/scipy/pull/10091) |
| `D-FREIA-001` | vislearn/FrEIA | Invertible NNs (AI) | $m_{\text{rev}}$ | `verified_full` | [Issue #140](https://github.com/vislearn/FrEIA/issues/140) \| [Commit 0f100e0](https://github.com/vislearn/FrEIA/commit/0f100e008deda5c8521a4ba7014f0376ed5a0eb7) \| [Commit fa7b45d](https://github.com/vislearn/FrEIA/commit/fa7b45d91710f9113bc000298b4a8e6aecdbcb23) |
| `E-ORDINARYDIFFEQ-001` | SciML/OrdinaryDiffEq.jl | Symplectic Solvers | $m_{\text{rev}}$ | `verified_full` | [Issue #577](https://github.com/SciML/OrdinaryDiffEq.jl/issues/577) \| [PR #578](https://github.com/SciML/OrdinaryDiffEq.jl/pull/578) \| [Commit fc76440](https://github.com/SciML/OrdinaryDiffEq.jl/commit/fc76440e23ec634bed9b0686ad2111ba8d01ccc9) |
| `E-ORDINARYDIFFEQ-002` | SciML/OrdinaryDiffEq.jl | Adaptive Step Solvers | $m_{\text{rev}}$ | `verified_full` | [Issue #1312](https://github.com/SciML/OrdinaryDiffEq.jl/issues/1312) \| [Issue #60](https://github.com/SciML/DiffEqPhysics.jl/issues/60) \| [PR #1313](https://github.com/SciML/OrdinaryDiffEq.jl/pull/1313) |
| `E-PETSC-001` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `verified_full` | [GitLab Issue #1618](https://gitlab.com/petsc/petsc/-/issues/1618) \| [MR !7700](https://gitlab.com/petsc/petsc/-/merge_requests/7700) \| [Commit b07ab1d](https://gitlab.com/petsc/petsc/-/commit/b07ab1d94b3b556e52636876d50f19ae1cf0398a) |
| `E-PETSC-002` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `candidate_full` | [GitLab Issue #1869](https://gitlab.com/petsc/petsc/-/issues/1869) |
| `E-PETSC-003` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `candidate_full` | [GitLab Issue #1862](https://gitlab.com/petsc/petsc/-/issues/1862) |
| `E-PETSC-005` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `candidate_full` | [GitLab Issue #840](https://gitlab.com/petsc/petsc/-/issues/840) |
| `E-PETSC-006` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `candidate_full` | [GitLab Issue #1583](https://gitlab.com/petsc/petsc/-/issues/1583) \| [Commit 6b095a8](https://gitlab.com/petsc/petsc/-/commit/6b095a85e4a7400e1f5005aabbce4fbe90ab3d26) |
| `E-PETSC-007` | petsc/petsc | Exascale Solvers | $m_{\text{conv}}$ | `candidate_full` | [GitLab Issue #1667](https://gitlab.com/petsc/petsc/-/issues/1667) |
| `E-SUNDIALS-001` | LLNL/sundials | Nonlinear Solvers | $m_{\text{mono}}$ | `verified_full` | [Issue #702](https://github.com/LLNL/sundials/issues/702) \| [PR #787](https://github.com/LLNL/sundials/pull/787) |
| `E-SUNDIALS-002` | LLNL/sundials | ODE/DAE Solvers | $m_{\text{conv}}$ | `verified_full` | [PR #548](https://github.com/LLNL/sundials/pull/548) |
| `E-SUNDIALS-003` | LLNL/sundials | ODE/DAE Solvers | $m_{\text{conv}}$ | `verified_full` | [PR #888](https://github.com/LLNL/sundials/pull/888) |
| `E-SUNDIALS-004` | LLNL/sundials | Adjoint Solvers | $m_{\text{rev}}$ | `verified_full` | [Source](https://github.com/LLNL/sundials/blob/main/CHANGELOG.md) |
| `E-SUNDIALS-005` | LLNL/sundials | Step Control | $m_{\text{conv}}$ | `verified_full` | [PR #325](https://github.com/LLNL/sundials/pull/325) \| [Commit dd0fc3d](https://github.com/LLNL/sundials/commit/dd0fc3db066275dc0a5b383764894317d454f398) |
| `E-SUNDIALS-006` | LLNL/sundials | Krylov Solvers | $m_{\text{conv}}$ | `verified_full` | [Commit ecb5825](https://github.com/LLNL/sundials/commit/ecb58259a7ec2a42ba114e8b62c7187f9e44820c) |
| `E-SUNDIALS-007` | LLNL/sundials | Multirate ODE | $m_{\text{conv}}$ | `verified_full` | [PR #763](https://github.com/LLNL/sundials/pull/763) \| [Commit 5f5a8c3](https://github.com/LLNL/sundials/commit/5f5a8c3facdd413e54e02361afc47a2032091175) |
| `E-SUNDIALS-008` | LLNL/sundials | Sensitivity Solvers | $m_{\text{conv}}$ | `verified_full` | [Issue #5004](https://github.com/mfem/mfem/issues/5004) \| [PR #764](https://github.com/LLNL/sundials/pull/764) \| [Commit 49763f3](https://github.com/LLNL/sundials/commit/49763f35da7bacd3a384b12ec46feb1f83422807) |
| `E-SUNDIALS-010` | LLNL/sundials | DAE Stiff Solvers | $m_{\text{conv}}$ | `verified_full` | [Issue #311](https://github.com/LLNL/sundials/issues/311) \| [PR #324](https://github.com/LLNL/sundials/pull/324) |
| `E-TRILINOS-001` | trilinos/Trilinos | Multiphysics | $m_{\text{conv}}$ | `verified_full` | [Issue #7680](https://github.com/trilinos/Trilinos/issues/7680) \| [Commit c7f0d92](https://github.com/trilinos/Trilinos/commit/c7f0d92) |
| `F-GRAPHBLAS-001` | SuiteSparse:GraphBLAS | Graph Algorithms | $m_{\text{inv}}$ | `verified_full` | [Issue #244](https://github.com/DrTimothyAldenDavis/GraphBLAS/issues/244) \| [Commit ffaa21e](https://github.com/DrTimothyAldenDavis/GraphBLAS/commit/ffaa21e82974709e4604497a63ba7e702f848af) |
| `F-SCIPY-001` | scipy/scipy (sparse) | Sparse Matrices | $m_{\text{inv}}$ | `verified_full` | [Issue #6401](https://github.com/scipy/scipy/issues/6401) \| [PR #6405](https://github.com/scipy/scipy/pull/6405) |
| `F-EIGEN-001` | libeigen/eigen | Sparse Matrices | $m_{\text{conv}}$ | `verified_full` | [GitLab Issue #718](https://gitlab.com/libeigen/eigen/-/work_items/718) |
| `F-SUITESPARSE-002` | SuiteSparse CHOLMOD | Cholesky Sparse | $m_{\text{mono}}$ | `verified_full` | [Commit c0b141a](https://github.com/DrTimothyAldenDavis/SuiteSparse/commit/c0b141a984939884df4067df9994833c93547d22) \| [Commit b6ed7c9](https://github.com/DrTimothyAldenDavis/SuiteSparse/commit/b6ed7c905e32c46c20285e8582dbdb95e439ef17) |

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
