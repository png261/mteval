# MTEval Common Dataset Template Specification

> **Status.** Template of the earlier "v1.2 deep-telemetry" layout. The published v1.0 packages follow [PACKAGE_SCHEMA_v1.md](PACKAGE_SCHEMA_v1.md) instead; this file is kept for reference.
**Schema Version:** `mteval-v1.2-deep-telemetry`  
**Purpose:** Standardizes all metamorphic testing evaluation datasets (small, medium, large, and scientific domains) into an identical, reproducible, and verifiable format.

---

## 1. Directory & File Architecture
Every subject dataset (e.g. `subjects/sqlite/`, `subjects/duckdb/`, `subjects/b-pocketfft-001/`) must contain exactly the following standardized components:

```
<subject_id>/
├── subject_meta.json         # High-level metadata, schema version, domain, and component counts
├── mr_spec.json              # Formal algebraic properties & oracle definitions for all MRs
├── pairs.json                # Standardized test pairs with relative input paths
├── pairs.jsonl               # Line-delimited JSON stream of test pairs
├── inputs/                   # Standalone, runnable input files for arm A and arm B
│   ├── 0_a.<ext>
│   ├── 0_b.<ext>
│   └── ...
├── elements.npz              # Exact execution coverage arrays (lines, branches, funcs, hits)
├── elements_meta.json        # Coverage element metadata (n_line, n_branch, n_func)
├── outputs.npz               # Baseline oracle execution outputs and status digests
├── clean.json                # Baseline execution results, durations, and status codes
├── distances.npz             # Precomputed NxN diversity matrices (coverage, input, output)
├── mutants_all.json          # Complete list of mutants with exact locations, operators & kills
├── mutant_subsumption.json   # Dynamic mutant subsumption graph and minimal mutants
├── realbugs.json             # Historical defect records with verified fixes and commit URLs
├── real_defects.json         # Defect4MR-standardized list of real defects
├── sbfl_spectra.npz          # Spectrum-based fault localization matrix [e_p, e_f, n_p, n_f]
├── suites.jsonl              # Pre-sampled evaluation test suites across sample sizes k
├── source/                   # Snapshot of target subject source code (e.g., sqlite3.c)
│   └── <target_source>
└── MANIFEST.sha256           # Cryptographic SHA-256 integrity manifest covering every file
```

---

## 2. File Specifications & Schemas

### 2.1 `subject_meta.json`
Contains core telemetry and descriptive metadata:
```json
{
  "schema_version": "mteval-v1.2-deep-telemetry",
  "source_benchmark": "MTEval-Tier1-Large",
  "subject_id": "SQLITE",
  "name": "SQLite Database Engine",
  "language": "C",
  "domain": "Relational DBMS",
  "source_file": "sqlite3.c",
  "loc": 150000,
  "n_covered_lines": 76248,
  "n_branches": 43065,
  "n_funcs": 3661,
  "n_mrs": 6,
  "mrs": ["norec", "where", "having", "groupby", "distinct", "aggregate"],
  "mr_categories": {
    "norec": "optimization_invariance",
    "where": "partition_invariance"
  },
  "n_pairs": 6000,
  "n_mutants_total": 2000,
  "n_mutants_killable": 535,
  "n_minimal_mutants": 42,
  "n_realbugs": 41,
  "n_verified_realbugs": 29,
  "n_candidate_realbugs": 12,
  "realbug_detect_count": 1,
  "telemetry_features": [
    "full_raw_outputs_npz",
    "exact_line_hit_counts",
    "exact_branch_hit_counts",
    "exact_func_hit_counts",
    "precomputed_pairwise_distances",
    "precomputed_mutant_subsumption_graph",
    "precomputed_sbfl_spectra",
    "self_contained_source_snapshot",
    "standalone_portable_inputs"
  ]
}
```

### 2.2 `mr_spec.json`
Formal specification of each metamorphic relation:
```json
{
  "norec": {
    "name": "Non-optimizing Reference Engine Comparison (NoREC)",
    "category": "optimization_invariance",
    "description": "The count of rows satisfying a WHERE predicate must equal the SUM of CASE WHEN predicate THEN 1 ELSE 0 END without WHERE optimization.",
    "algebraic_properties": ["count_preserving", "plan_orthogonal", "optimization_invariant"],
    "oracle_rule": "COUNT(SELECT * WHERE p) == SUM(SELECT CASE WHEN p THEN 1 ELSE 0 END)"
  }
}
```

### 2.3 `pairs.json` & `inputs/`
Every test pair points directly to portable, self-contained files inside `inputs/`:
```json
[
  {
    "id": 0,
    "mr": "norec",
    "suite": 1,
    "name": "sqlite_norec.log_10171.sql",
    "input_a": "inputs/0_a.sql",
    "input_b": "inputs/0_b.sql"
  }
]
```

### 2.4 `elements.npz` & `elements_meta.json`
Exact coverage execution hit arrays for each arm:
- `{pid}_a_line`, `{pid}_b_line`: 1D array of executed line numbers (`int32`).
- `{pid}_a_branch`, `{pid}_b_branch`: 1D array of executed branch IDs (`int32`).
- `{pid}_a_func`, `{pid}_b_func`: 1D array of executed function IDs (`int32`).
- `{pid}_a_hits`, `{pid}_b_hits`: 1D array of execution hit counts (`int32`).

### 2.5 `distances.npz`
Exact precomputed $N \times N$ pairwise diversity distance matrices:
- `coverage_jaccard`: Pairwise line-coverage Jaccard distance matrix ($1.0 - \frac{|L_i \cap L_j|}{|L_i \cup L_j|}$).
- `input_dist`: Pairwise input diversity distance matrix (e.g., token Jaccard distance on SQL/queries).
- `output_dist`: Pairwise output distance matrix.

### 2.6 `mutants_all.json` & `mutant_subsumption.json`
- `mutants_all.json`: Complete record of each mutant with exact source file, line number, column, mutation operator, and list of test pairs that killed or crashed it.
- `mutant_subsumption.json`:
```json
{
  "n_killable_mutants": 535,
  "n_minimal_mutants": 42,
  "minimal_mutants": [0, 4, 12, ...],
  "subsumption_graph": {
    "0": [4, 12]
  }
}
```

### 2.7 `realbugs.json` & `real_defects.json` (Defect4MR Standard)
Matches Defect4MR's exact ground-truth defect schema:
```json
{
  "defect_id": "SQLITE-DEFECT-121",
  "bug_report_id": 121,
  "project": "SQLite Database Engine",
  "domain": "Relational DBMS",
  "status": "verified_full",
  "has_real_fix": true,
  "date": "2019-08-27",
  "title": "Unexpected affinity conversion is performed for the IN operator",
  "oracle": "NoREC",
  "pattern": "m_inv",
  "pattern_name": "Invariance, Equivalence & CSG Symmetry",
  "fix_commit": "7f5168a76a400fc2",
  "source_urls": [
    "https://sqlite.org/src/info/7f5168a76a400fc2",
    "https://github.com/sqlite/sqlite/commit/7f5168a76a400fc2"
  ],
  "revisions": {
    "buggy": "7f5168a76a400fc2^",
    "fixed": "7f5168a76a400fc2"
  },
  "mechanism": "Unexpected affinity conversion is performed for the IN operator. Metamorphic oracle rule (NoREC) exposed an unexpected query result. Resolved in SQLite trunk by check-in commit 7f5168a76a400fc2.",
  "detecting_pairs": [],
  "detect_count": 0,
  "na_count": 279,
  "passing_count": 3682,
  "cdiff_sensitive": true,
  "cbranch_sensitive": false
}
```

### 2.8 `sbfl_spectra.npz`
Spectrum-based fault localization matrix:
- `realbug_spectra`: Matrix of shape $(L, 4)$ where columns represent $[e_p, e_f, n_p, n_f]$ for all $L$ covered lines.
- `lines`: Array of line indices $[0, L-1]$.

### 2.9 `suites.jsonl`
Pre-sampled evaluation test suites across sample sizes $k \in \{25, 50, 100, 200\}$:
```jsonl
{"suite_id": "k25_s00", "size": 25, "pair_indices": [12, 45, 98, ...]}
```

---

## 3. Dataset Validation
Any dataset can be validated using the built-in CLI:
```bash
mteval dataset validate sqlite
# or by directory path:
mteval dataset validate /path/to/subject_dir
```
Output:
```
[✓] Subject 'sqlite' fully conforms to MTEval Common Template (Schema v1.2 Deep-Telemetry).
```
