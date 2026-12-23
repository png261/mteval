# MTEval Common Dataset Specification (v1.2 Deep-Telemetry)

> **Status.** This is the design document of an earlier package layout ("v1.2 deep-telemetry", with certification and signatures). The published v1.0 packages do not follow it: their layout is in [PACKAGE_SCHEMA_v1.md](PACKAGE_SCHEMA_v1.md), and the audit that replaced the certification is in [QUALITY_GATE.md](QUALITY_GATE.md). The file is kept for reference.

[![Schema Version](https://img.shields.io/badge/Schema-v1.2--deep--telemetry-blue.svg)](DATASET_SPEC.md)
[![Dataset audit](https://img.shields.io/badge/Dataset_audit-errors%20%2B%20warnings-blue.svg)](QUALITY_GATE.md)
[![Standard](https://img.shields.io/badge/Defect4MR-Traceable-orange.svg)](LARGE_BENCHMARK.md)

This document specifies the mandatory directory structure, schema contracts, binary formats, and mathematical invariants for all benchmark subjects in the **MTEval** evaluation framework.

---

## 📌 Architecture Overview

Every certified benchmark subject must be self-contained, cryptographically signed, and structured as follows:

```
<subject_dir>/
├── subject_meta.json       # Core subject metadata & telemetry configuration
├── mr_spec.json            # Formal algebraic properties & oracle rules per MR
├── pairs.json              # Full test pair manifests with relative input references
├── pairs.jsonl             # Streaming line-delimited JSON representation
├── elements.npz            # Memory-mapped exact hit count & line coverage arrays
├── elements_meta.json      # Dimension bounds (n_line, n_branch, n_func)
├── outputs.npz             # Normalized execution outputs & SHA-1 digests
├── clean.json              # Unmutated baseline verdicts & pass/fail statuses
├── distances.npz           # Precomputed pairwise distance matrices (cov, input, output)
├── mutants_all.json        # Full mutation catalog with exact kill indices
├── mutant_subsumption.json # Dynamic subsumption hierarchy & minimal mutants
├── realbugs.json           # Defect4MR real defect records with repository commit URLs
├── real_defects.json       # Standardized list of verified defects
├── sbfl_spectra.npz        # Spectrum-based fault localization matrix [e_p, e_f, n_p, n_f]
├── suites.jsonl            # Pre-sampled standardized evaluation test suites
├── MANIFEST.sha256         # Cryptographic SHA-256 integrity manifest (all files)
├── inputs/                 # Standalone, portable test cases ({pid}_a.*, {pid}_b.*)
└── source/                 # Standalone C/C++ header or source snapshot
```

---

## 🏛️ The 16 Mandatory Artifacts

| # | Artifact | Format | Description |
|---|:---|:---:|:---|
| 1 | `subject_meta.json` | JSON | Primary metadata: LOC, line count, language, domain, and telemetry capabilities. |
| 2 | `mr_spec.json` | JSON | Formal MR specifications: algebraic properties, categories, and executable oracle rules. |
| 3 | `pairs.json` | JSON | Test pair manifests linking source input `input_a` and follow-up `input_b`. |
| 4 | `pairs.jsonl` | JSONL | Streaming line-by-line format for memory-efficient iteration across large suites. |
| 5 | `elements.npz` | Compressed NPZ | Exact basic block, line, branch, and function hit counts. Loaded via `mmap_mode='r'`. |
| 6 | `elements_meta.json` | JSON | Instrumentation dimensions (`n_line`, `n_branch`, `n_func`). |
| 7 | `outputs.npz` | Compressed NPZ | Baseline execution values `[status, hash]` for oracle verification. |
| 8 | `clean.json` | JSON | Pass/fail status and output digests on unmutated baseline. |
| 9 | `distances.npz` | Compressed NPZ | Pairwise $N \times N$ symmetric distance matrices (`coverage_jaccard`, `input_dist`). |
| 10 | `mutants_all.json` | JSON | Complete mutant catalog containing mutation operator, location, and kill sets. |
| 11 | `mutant_subsumption.json`| JSON | Minimal mutant basis and dynamic subsumption directed acyclic graph (DAG). |
| 12 | `realbugs.json` | JSON | Historical real defects mapped to detecting test pairs. |
| 13 | `real_defects.json` | JSON | Defect4MR-compliant records with verified repository fix commits and source URLs. |
| 14 | `sbfl_spectra.npz` | Compressed NPZ | SBFL spectrum matrix $[e_p, e_f, n_p, n_f]$ satisfying conservation laws. |
| 15 | `suites.jsonl` | JSONL | Standard pre-sampled evaluation suites for $k \in \{25, 50, 100, 200\}$. |
| 16 | `MANIFEST.sha256` | Plain Text | Cryptographic SHA-256 hashes of all artifacts for tamper prevention. |

---

## 📐 Mathematical Invariants

### 1. Pairwise Distance Matrices (`distances.npz`)

For any test suite of size $N$, the precomputed distance matrices $D \in \mathbb{R}^{N \times N}$ must satisfy:

1. **Zero Diagonal**: $\forall i, D_{ii} = 0.0$.
2. **Symmetry**: $\forall i, j, D_{ij} = D_{ji}$ ($\|D - D^T\|_\infty < 10^{-4}$).
3. **Bounded Range**: $\forall i, j, 0.0 \le D_{ij} \le 1.0$.
4. **Non-Degeneracy**: $\sigma(D) > 10^{-4}$ (matrices must not collapse to constant zero).

#### Coverage Jaccard Distance Formula:
$$D_{\text{cov}}(p_i, p_j) = 1.0 - \frac{|Cov(p_i) \cap Cov(p_j)|}{|Cov(p_i) \cup Cov(p_j)|}$$

Computed via memory-clean blocked BLAS ($1,000$-row blocks) to eliminate swap thrashing on large matrices ($6,000 \times 6,000$).

### 2. SBFL Spectrum Conservation (`sbfl_spectra.npz`)

For each instrumented line $l \in [0, L-1]$, the spectrum vector $[e_p(l), e_f(l), n_p(l), n_f(l)]$ must satisfy:

$$\forall l, \quad e_p(l) + n_p(l) = N_{\text{pass}}$$
$$\forall l, \quad e_f(l) + n_f(l) = N_{\text{fail}}$$
$$N_{\text{pass}} + N_{\text{fail}} = N_{\text{total}}$$

where:
- $e_p(l)$: Passing pairs that executed line $l$.
- $n_p(l)$: Passing pairs that did NOT execute line $l$.
- $e_f(l)$: Failing pairs that executed line $l$.
- $n_f(l)$: Failing pairs that did NOT execute line $l$.

---

## 🔍 Validation & Quality Assurance

To check whether a dataset conforms to this specification:

```bash
# Template conformance check
mteval dataset validate <path_or_subject_id>

# Full 5-Pillar certification audit
mteval dataset audit <path_or_subject_id>
```
