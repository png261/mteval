# MTEval Large-System Benchmark (v1-preview)

[![Subjects](https://img.shields.io/badge/Large_subjects-SQLite_%7C_DuckDB_%7C_Z3-blue.svg)](LARGE_BENCHMARK.md)
[![Audit](https://img.shields.io/badge/Dataset_audit-0_errors%20%2B%20warnings-blue.svg)](QUALITY_GATE.md)

The large tier of the **v1-preview** release (Zenodo `10.5281/zenodo.24424157`, published as v1.0 on 09/12/2026) contains **three**
subjects: SQLite, DuckDB and Z3, at the versions used by Ba et al. (ISSTA 2026). CVC4 and TVM are not in the release
(CVC4's whole population of 21,181 mutants would take about 2,800 worker-hours), and the old "CERTIFIED_GOLD" rating
no longer exists (see [QUALITY_GATE.md](QUALITY_GATE.md)). The whole release (11 subjects) is described in
[release_v1/DATASHEET.md](release_v1/DATASHEET.md).

## Summary

| | SQLite | DuckDB | Z3 |
|:---|:---:|:---:|:---:|
| Domain | Embedded DBMS | Columnar DBMS | SMT solver |
| Version | 3.40.2 | 0.5.1 | 4.13.0 |
| Metamorphic relations | 6 (`aggregate`, `distinct`, `groupby`, `having`, `norec`, `where`) | 6 (same) | 3 (`fsat`, `funsat`, `sae`) |
| LOC (non-blank, non-comment) | 152,866 | 152,908 | 507,768 |
| Test pairs (valid) | 6,000 (6,000) | 6,000 (5,990) | 3,000 (2,138) |
| Mutants (Mull `cxx_default`, whole population) | 19,328 (33 of 19,361 excluded) | 14,328 (35 of 14,363 excluded) | 6,628 |
| Mutants reached by any pair | 6,112 | 4,053 | 1,306 |
| Mutants killed, crash cells counted | 960 | 940 | 125 (incl. SAE pairs) |
| Mutants killed, default ground truth | 732 | 613 | 96 |

Excluded mutants hang the program, run out of memory or run longer than 6 hours; they are listed in each package.
The default ground truth ignores (mutant, pair) cells with a crash or a timeout (the MR is not really checked there);
23% (SQLite) and 35% (DuckDB) of killed mutants are killed only through crash cells; for Z3 it also ignores SAE pairs, which are used for coverage and MC only,
as in Ba et al.

## How to use this data

- The pair inputs are real SQLancer logs for SQLite and DuckDB (one generated database per pool) and YinYang/SAE
  formulas for Z3; every pair has its own source input.
- Treat `telemetry["kill_matrix"]` as an **upper bound** of the ground truth and prefer `telemetry["kill_matrix_strict"]`: a crash in one arm changes the output and looks like an MR violation.
- Only 20-32% of the mutants are ever executed. Scores over all mutants (`MS_mt`) are compressed; use `MS_mt_rel`, or restrict to `telemetry["mutant_reached"]`.
- `MS_mt_crash` and `MR_FDR` count crashes as detections, so the crash-dominated mutants inflate them (`telemetry["mutant_crash_dominated"]`).
- k-MR adequacy with k >= 2 is undefined here: no source query is shared across MRs.

## Packaging & checksums

| Subject | Tarball | Size | MD5 | SHA-256 |
|:---|:---|:---:|:---|:---|
| SQLite | `mteval_sqlite_v1.tar.gz` | 761.3 MB | `f3cf7317c465cc5f6986eb0f35bd70b0` | `9d3a5ea4486b2c563908ffe2a964e5c8d022eb8e2cc6f67f35522918c443ea33` |
| DuckDB | `mteval_duckdb_v1.tar.gz` | 753.7 MB | `c21a34e136829bd69d7672dbd08fe158` | `4c50f1ca0c365a8e52af9796d2a8b3d0d63f73c634d2b4fa355e5add87a01674` |
| Z3 | `mteval_z3_v1.tar.gz` | 595.5 MB | `535a116ff5afd8010fe06d2e66d6e620` | `dff4a5782cddb5de4d6ebefc9e8e68828aad91ed03a5f5c5b33a3d206c8e3b30` |

The same values are registered in `mteval/data/catalog.json`. The deposit is a restricted draft: downloading it needs a
Zenodo token with access to the deposit (`ZENODO_TOKEN`) until it is published.
