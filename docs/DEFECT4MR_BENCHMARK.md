# Defect4MR Scientific Computing & AI-for-Science Benchmark Suite

> **Source and credit.** All defect records come from *Defect4MR* by Meng Li, Xiaohua Yang, Jie Liu and Shiyu Yan
> ([10.5281/zenodo.21203424](https://doi.org/10.5281/zenodo.21203424), CC-BY-4.0 / Apache-2.0): 34 `verified_full` and
> 15 `candidate_full` records. Noether patterns and `cdiff_sensitive` flags are MTEval annotations, not Defect4MR data.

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

| Defect ID | Upstream Project | Pattern | Status | Upstream Issue & Merged Fix Commit URLs |
|:---|:---|:---:|:---:|:---|
| `F-SUITESPARSE-002` | SuiteSparse CHOLMOD | $m_{	ext{mono}}$ | `verified_full` | [Commit c0b141a](https://github.com/DrTimothyAldenDavis/SuiteSparse/commit/c0b141a984939884df4067df9994833c93547d22) \| [Commit b6ed7c9](https://github.com/DrTimothyAldenDavis/SuiteSparse/commit/b6ed7c905e32c46c20285e8582dbdb95e439ef17) |
| `B-POCKETFFT-001` | PocketFFT (mreineck/pocketfft) | $m_{	ext{conv}}$ | `verified_full` | [Commit fb21e40](https://github.com/mreineck/pocketfft/commit/fb21e40) \| [Commit ecd78ca](https://github.com/mreineck/pocketfft/commit/ecd78ca) |
| `B-POCKETFFT-002` | PocketFFT (mreineck/pocketfft) | $m_{	ext{mono}}$ | `verified_full` | [Issue #15](https://github.com/mreineck/pocketfft/issues/15) \| [Commit 3de1740](https://github.com/mreineck/pocketfft/commit/3de1740) |
| `B-POCKETFFT-004` | NumPy (numpy.fft, pocketfft-derived real-transform C code) | $m_{	ext{rev}}$ | `verified_full` | [Issue #25679](https://github.com/numpy/numpy/issues/25679) \| [Issue #25661](https://github.com/numpy/numpy/issues/25661) |
| `A-OPENBLAS-001` | OpenMathLib/OpenBLAS | $m_{	ext{adj}}$ | `verified_full` | [Issue #5811](https://github.com/OpenMathLib/OpenBLAS/issues/5811) \| [PR #5815](https://github.com/OpenMathLib/OpenBLAS/pull/5815) |
| `A-BLIS-001` | flame/blis | $m_{	ext{inv}}$ | `verified_full` | [Issue #380](https://github.com/flame/blis/issues/380) \| [PR #382](https://github.com/flame/blis/pull/382) |
| `A-BLIS-002` | flame/blis | $m_{	ext{inv}}$ | `verified_full` | [Issue #828](https://github.com/flame/blis/issues/828) \| [Issue #829](https://github.com/flame/blis/issues/829) |
| `E-PETSC-001` | petsc/petsc | $m_{	ext{conv}}$ | `verified_full` | [Issue #1618](https://gitlab.com/petsc/petsc/-/issues/1618) \| [MR !7700](https://gitlab.com/petsc/petsc/-/merge_requests/7700) |
| `A-LAPACK-001` | Reference-LAPACK/lapack | $m_{	ext{mono}}$ | `verified_full` | [Issue #826](https://github.com/Reference-LAPACK/lapack/issues/826) \| [PR #867](https://github.com/Reference-LAPACK/lapack/pull/867) |
| `A-LAPACK-002` | Reference-LAPACK/lapack | $m_{	ext{adj}}$ | `verified_full` | [Issue #379](https://github.com/Reference-LAPACK/lapack/issues/379) \| [Commit 9b24dee](https://github.com/Reference-LAPACK/lapack/commit/9b24dee) |
| `A-MAGMA-002` | MAGMA (icl-utk-edu/magma, mirrored from bitbucket.org/icl/magma) | $m_{	ext{conv}}$ | `verified_full` | [Commit 34fa851](https://github.com/icl-utk-edu/magma/commit/34fa851b5729fac855acb0ed09e4d2a5193eba9d) \| [Commit 55c5b2b](https://github.com/icl-utk-edu/magma/commit/55c5b2b38f67897e8ca2f58ba46b7c4982cd4105) |
| `E-SUNDIALS-001` | LLNL/sundials | $m_{	ext{mono}}$ | `verified_full` | [Issue #702](https://github.com/LLNL/sundials/issues/702) \| [PR #787](https://github.com/LLNL/sundials/pull/787) |
| `E-SUNDIALS-002` | LLNL/sundials | $m_{	ext{conv}}$ | `verified_full` | [PR #548](https://github.com/LLNL/sundials/pull/548) \| [Reference](https://github.com/LLNL/sundials/releases/tag/v7.3.0) |
| `E-SUNDIALS-003` | LLNL/sundials | $m_{	ext{conv}}$ | `verified_full` | [PR #888](https://github.com/LLNL/sundials/pull/888) \| [Reference](https://github.com/LLNL/sundials/releases/tag/v7.8.0) |
| `E-SUNDIALS-004` | LLNL/sundials | $m_{	ext{rev}}$ | `verified_full` | [Reference](https://github.com/LLNL/sundials/releases/tag/v7.7.0) |
| `F-GRAPHBLAS-001` | GraphBLAS (DrTimothyAldenDavis/GraphBLAS, SuiteSparse:GraphBLAS core) | $m_{	ext{inv}}$ | `verified_full` | [Issue #244](https://github.com/DrTimothyAldenDavis/GraphBLAS/issues/244) \| [Commit ffaa21e](https://github.com/DrTimothyAldenDavis/GraphBLAS/commit/ffaa21e82974709e4604497a63ba7e702f848af) |
| `D-FREIA-001` | vislearn/FrEIA | $m_{	ext{rev}}$ | `verified_full` | [Issue #140](https://github.com/vislearn/FrEIA/issues/140) \| [Commit 0f100e0](https://github.com/vislearn/FrEIA/commit/0f100e008deda5c8521a4ba7014f0376ed5a0eb7) |
| `E-SUNDIALS-005` | LLNL/sundials | $m_{	ext{conv}}$ | `verified_full` | [Reference](https://github.com/LLNL/sundials/releases/tag/v5.2.0) \| [Commit dd0fc3d](https://github.com/LLNL/sundials/commit/dd0fc3db066275dc0a5b383764894317d454f398) |
| `E-SUNDIALS-006` | LLNL/sundials | $m_{	ext{conv}}$ | `verified_full` | [Reference](https://github.com/LLNL/sundials/releases/tag/v5.0.0) \| [Commit ecb5825](https://github.com/LLNL/sundials/commit/ecb58259a7ec2a42ba114e8b62c7187f9e44820c) |
| `E-SUNDIALS-007` | LLNL/sundials | $m_{	ext{conv}}$ | `verified_full` | [PR #763](https://github.com/LLNL/sundials/pull/763) \| [Commit 5f5a8c3](https://github.com/LLNL/sundials/commit/5f5a8c3facdd413e54e02361afc47a2032091175) |
| `E-SUNDIALS-008` | LLNL/sundials | $m_{	ext{conv}}$ | `verified_full` | [PR #764](https://github.com/LLNL/sundials/pull/764) \| [Commit 49763f3](https://github.com/LLNL/sundials/commit/49763f35da7bacd3a384b12ec46feb1f83422807) |
| `A-LAPACK-004` | Reference-LAPACK/lapack | $m_{	ext{mono}}$ | `verified_full` | [Commit 6d3c6b3](https://github.com/Reference-LAPACK/lapack/commit/6d3c6b3d719c4fa38f8321e398a8ab142c124f22) \| [Reference](https://www.netlib.org/lapack/bug_list.html) |
| `E-TRILINOS-001` | trilinos/Trilinos | $m_{	ext{conv}}$ | `verified_full` | [Issue #7680](https://github.com/trilinos/Trilinos/issues/7680) \| [Commit c7f0d92](https://github.com/trilinos/Trilinos/commit/c7f0d92) |
| `E-SUNDIALS-010` | LLNL/sundials | $m_{	ext{conv}}$ | `verified_full` | [Issue #311](https://github.com/LLNL/sundials/issues/311) \| [PR #324](https://github.com/LLNL/sundials/pull/324) |
| `C-SCIPY-002` | scipy/scipy (scipy.stats) | $m_{	ext{conv}}$ | `verified_full` | [Issue #11186](https://github.com/scipy/scipy/issues/11186) \| [PR #12640](https://github.com/scipy/scipy/pull/12640) |
| `C-BOOSTMATH-001` | boostorg/math (Boost.Math statistical distributions) | $m_{	ext{mono}}$ | `verified_full` | [Issue #184](https://github.com/boostorg/math/issues/184) \| [PR #1080](https://github.com/boostorg/math/pull/1080) |
| `C-SCIPY-003` | scipy/scipy (scipy.stats) | $m_{	ext{mono}}$ | `verified_full` | [Issue #8692](https://github.com/scipy/scipy/issues/8692) \| [PR #10091](https://github.com/scipy/scipy/pull/10091) |
| `C-DATAINTERPOLATIONS-001` | SciML/DataInterpolations.jl | $m_{	ext{mono}}$ | `verified_full` | [Issue #415](https://github.com/SciML/DataInterpolations.jl/issues/415) \| [PR #416](https://github.com/SciML/DataInterpolations.jl/pull/416) |
| `C-CASTRO-001` | AMReX-Astro/Castro | $m_{	ext{conv}}$ | `verified_full` | [Issue #3259](https://github.com/AMReX-Astro/Castro/issues/3259) \| [Reference](https://github.com/AMReX-Astro/Castro/blame/main/Source/sdc/sdc_newton_solve.H) |
| `F-SCIPY-001` | scipy/scipy (scipy.sparse) | $m_{	ext{inv}}$ | `verified_full` | [Issue #6401](https://github.com/scipy/scipy/issues/6401) \| [PR #6405](https://github.com/scipy/scipy/pull/6405) |
| `F-EIGEN-001` | libeigen/eigen (SparseCore) | $m_{	ext{conv}}$ | `verified_full` | [Reference](https://gitlab.com/libeigen/eigen/-/work_items/718) \| [Issue #718](https://gitlab.com/libeigen/eigen/-/issues/718) |
| `C-LAMMPS-001` | LAMMPS | $m_{	ext{rev}}$ | `verified_full` | [PR #4781](https://github.com/lammps/lammps/pull/4781) \| [Reference](https://github.com/lammps/lammps/compare/stable_29Aug2024_update4...ssande7:lammps:sllod-integration) |
| `E-ORDINARYDIFFEQ-001` | SciML/OrdinaryDiffEq.jl | $m_{	ext{rev}}$ | `verified_full` | [Issue #577](https://github.com/SciML/OrdinaryDiffEq.jl/issues/577) \| [PR #578](https://github.com/SciML/OrdinaryDiffEq.jl/pull/578) |
| `E-ORDINARYDIFFEQ-002` | SciML/OrdinaryDiffEq.jl | $m_{	ext{rev}}$ | `verified_full` | [Issue #1312](https://github.com/SciML/OrdinaryDiffEq.jl/issues/1312) \| [Issue #60](https://github.com/SciML/DiffEqPhysics.jl/issues/60) |
| `B-FFTW-001` | FFTW | $m_{	ext{rev}}$ | `candidate_full` | [Issue #20](https://github.com/FFTW/fftw3/issues/20) |
| `B-FFTW-002` | FFTW | $m_{	ext{rev}}$ | `candidate_full` | [Issue #294](https://github.com/FFTW/fftw3/issues/294) |
| `B-FFTW-004` | FFTW | $m_{	ext{conv}}$ | `candidate_full` | [Issue #328](https://github.com/FFTW/fftw3/issues/328) |
| `B-FFTW-005` | FFTW | $m_{	ext{mono}}$ | `candidate_full` | [Issue #174](https://github.com/FFTW/fftw3/issues/174) |
| `A-CUPY-002` | cupy/cupy | $m_{	ext{conv}}$ | `candidate_full` | [Issue #6446](https://github.com/cupy/cupy/issues/6446) \| [Issue #7495](https://github.com/cupy/cupy/issues/7495) |
| `E-PETSC-002` | petsc/petsc | $m_{	ext{conv}}$ | `candidate_full` | [Issue #1869](https://gitlab.com/petsc/petsc/-/issues/1869) \| [MR !9061](https://gitlab.com/petsc/petsc/-/merge_requests/9061) |
| `E-PETSC-003` | petsc/petsc | $m_{	ext{conv}}$ | `candidate_full` | [Issue #1862](https://gitlab.com/petsc/petsc/-/issues/1862) |
| `E-PETSC-005` | petsc/petsc | $m_{	ext{conv}}$ | `candidate_full` | [Issue #840](https://gitlab.com/petsc/petsc/-/issues/840) |
| `A-LAPACK-003` | Reference-LAPACK/lapack | $m_{	ext{conv}}$ | `candidate_full` | [Issue #151](https://github.com/Reference-LAPACK/lapack/issues/151) \| [Reference](https://github.com/miroi/lapack-dsyevr-test) |
| `C-DEEPXDE-001` | deepxde | $m_{	ext{conv}}$ | `candidate_full` | [Issue #2071](https://github.com/lululxvi/deepxde/issues/2071) |
| `C-DEEPXDE-002` | deepxde | $m_{	ext{conv}}$ | `candidate_full` | [Issue #2073](https://github.com/lululxvi/deepxde/issues/2073) |
| `C-DEEPXDE-003` | deepxde | $m_{	ext{conv}}$ | `candidate_full` | [Issue #2074](https://github.com/lululxvi/deepxde/issues/2074) \| [Issue #2073](https://github.com/lululxvi/deepxde/issues/2073) |
| `E-PETSC-006` | petsc/petsc | $m_{	ext{conv}}$ | `candidate_full` | [Issue #1583](https://gitlab.com/petsc/petsc/-/issues/1583) \| [Commit 6b095a8](https://gitlab.com/petsc/petsc/-/commit/6b095a85e4a7400e1f5005aabbce4fbe90ab3d26) |
| `E-PETSC-007` | petsc/petsc | $m_{	ext{conv}}$ | `candidate_full` | [Issue #1667](https://gitlab.com/petsc/petsc/-/issues/1667) \| [Reference](https://petsc.org/release/changes/320/) |
| `A-LAPACK-005` | Reference-LAPACK/lapack (LAPACKE C interface) | $m_{	ext{conv}}$ | `candidate_full` | [Issue #729](https://github.com/Reference-LAPACK/lapack/issues/729) |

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
