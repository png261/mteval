# Changelog

## Unreleased

### Changed
* **Dataset quality audit replaces the 14-check "CERTIFIED_GOLD" gate.** `mteval dataset audit` /
  `audit_dataset` now return a report of hard errors, measured warnings and metrics (crash-contaminated
  kills, unreachable mutants, crash-dominated mutants, common-path blindness, ...) for the published v1
  package layout. No certificate or rating is produced; see `docs/QUALITY_GATE.md`.
* **Metrics return NaN, not 0.0, for undefined cases** (missing data, single-arm data, no minimal set,
  empty pooling); paired metrics no longer split a 2-D array into fake arms. Diagnostic rates
  (`false_alarm_rate`, `false_security_rate`, `saturation_rate`) are NaN when undefined, and
  meta-metrics reject non-finite input.
* `Subject` marks `build_fail` / `tce_equivalent` mutants invalid, derives `minimal_mask` from the kill
  matrix, reads `source_ids` and the `timedout` field, and exposes `kill_matrix_strict`, `mutant_reached`
  and `mutant_crash_dominated`.
* Experiment scripts no longer impute correlations or jitter constant metrics.
* **Package layout.** `mteval.metrics` and `mteval.meta_metrics` now hold one module per metric /
  meta-metric, grouped by family. `mteval.meta_analysis` is split: the meta-metrics moved to
  `mteval.meta_metrics`; pooling, bootstrap, Holm and reporting moved to `mteval.inference`.
  `mteval.data_loader` keeps the download side; template, quality audit and the Zenodo uploader moved
  to `mteval.dataset`; packaged JSON moved to `mteval/data/`. `mteval.cli` is a package.
  `factory/` and `scripts/` became `tools/{build,publish,repro}`.
* Tests mirror the package layout.
* `experiments/outputs/` is no longer tracked.

### Security
* Removed a hard-coded Zenodo API token from the maintenance scripts; they now read `ZENODO_TOKEN`.
  The token remains in the git history and must be revoked.

### Removed
* Duplicate Kendall / Spearman / Holm implementations (single copy in `mteval.meta_metrics`).
