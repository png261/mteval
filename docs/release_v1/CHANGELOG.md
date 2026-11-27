# Changelog: MTEval v1 packages

## 27/11/2026: schema v1 (not yet released)

* All packages converted to `mteval-package/1` (`docs/PACKAGE_SCHEMA_v1.md`): one input encoding in `pairs.json`;
  structured `subject_meta.json`; new `mr_spec.json`, `population.json`, `expected_metrics.json`, `README.md`;
  `fetch_inputs.sh` replaces `fetch_sir.sh` / `fetch_grep_inputs.sh`. Coverage and kill data unchanged.
* Package versions: 1.1.0 for the SIR programs (they also gained seeded faults), 1.0.1 for the others.

## 27/11/2026: SIR seeded faults

* tcas, tot_info, replace, schedule, schedule2, grep: `faults/` (every SIR faulty version run on every valid pair;
  `faults/orig.json` control with no kills) and `seeded_faults` in `subject_meta.json`. Other files unchanged
  (checked against the previous MANIFEST).

## 27/11/2026: new subjects

* CVC4 (coverage and MC only), schedule (ratio 0.999 deviation), grep, schedule2.

## 26-27/11/2026: Z3

* Z3 added; two pairs with an empty coverage side marked `cov_empty` (ids 346, 862).

## 24/11/2026: first preview

* SQLite, DuckDB, tcas, tot_info, replace. DuckDB kills restricted to valid pairs.
