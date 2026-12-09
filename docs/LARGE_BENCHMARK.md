# MTEval Large DBMS Benchmark (v1-preview)

[![Subjects](https://img.shields.io/badge/Large_subjects-SQLite_%7C_DuckDB-blue.svg)](LARGE_BENCHMARK.md)
[![Audit](https://img.shields.io/badge/Dataset_audit-0_errors%20%2B%20warnings-blue.svg)](QUALITY_GATE.md)

The large-system part of the **v1-preview** release (Zenodo `10.5281/zenodo.24424157`, published as v1.0 on 09/12/2026) contains **two** subjects:
SQLite and DuckDB. Earlier versions of this page also listed Z3, CVC4 and TVM and a "CERTIFIED_GOLD" rating; those
subjects are **not** in the current release, their figures are unverified, and the rating no longer exists
(see [QUALITY_GATE.md](QUALITY_GATE.md)).

All numbers below were measured from the downloaded packages (checksums verified) with `mteval dataset audit`.

## Summary

| | SQLite | DuckDB |
|:---|:---:|:---:|
| Domain | Embedded DBMS | Columnar DBMS |
| Metamorphic relations | 6 (`aggregate`, `distinct`, `groupby`, `having`, `norec`, `where`) | 6 (same) |
| Test pairs (valid) | 6,000 (6,000) | 6,000 (5,990) |
| Mutants (Mull, sampled) | 2,000 | 1,995 |
| Mutants reached by any pair | 34% | 29% |
| Mutants killed (raw MR violation) | 120 | 125 |
| Killed, genuine violations only (`kill_matrix_strict`) | 90 | 81 |
| Killed mutants that depend on kill-and-crash cells | 30 (25%) | 44 (35%) |
| (mutant, pair) cells both killed and crashed | 8,559 | 2,804 |
| Mutants crashing on >= 90% of pairs | 106 | 51 |
| Kill rate among reached mutants | 17.6% | 21.8% |
| Lines / branches / functions in the coverage universe | 76,248 / 50,675 / 4,196 | 88,626 / 183,919 / 31,335 |
| Pairs with identical source/follow-up coverage | 0% | 0% |
| Real-defect data in the package | none | none |
| Audit | 0 errors, 3 warnings | 0 errors, 3 warnings |

## How to use this data

- The pair inputs are real SQLancer logs (12,006 standalone `.sql` files per subject); every pair has its own source query.
- Treat `telemetry["kill_matrix"]` as an **upper bound** of the ground truth and prefer `telemetry["kill_matrix_strict"]`: a crash in one arm changes the output and looks like an MR violation.
- Only about a third of the mutants are ever executed. Scores over all mutants (`MS_mt`) are compressed; use `MS_mt_rel`, or restrict to `telemetry["mutant_reached"]`.
- `MS_mt_crash` and `MR_FDR` count crashes as detections, so the crash-dominated mutants inflate them (`telemetry["mutant_crash_dominated"]`).
- k-MR adequacy with k >= 2 is undefined here: no source query is shared across MRs.

## Packaging & checksums

| Subject | Tarball | Size | MD5 | SHA-256 |
|:---|:---|:---:|:---|:---|
| SQLite | `mteval_sqlite_v1.tar.gz` | 412.1 MB | `0bd0ff0edc193600e601aca360a4dad9` | `dc04c6e4b2b9f6c355df6cc5a055a1485081d41217691971f30307aa73eb322e` |
| DuckDB | `mteval_duckdb_v1.tar.gz` | 427.6 MB | `0a1449bbba569c3ce39ef3f6dc242587` | `cedb6614c28c0a26468344456e47321fea4c55c73b886d5beeace087067ee0b8` |

The same values are registered in `mteval/data/catalog.json`. The deposit is a restricted draft: downloading it needs a
Zenodo token with access to the deposit (`ZENODO_TOKEN`) until it is published.
