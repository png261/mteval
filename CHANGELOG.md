# Changelog

## Unreleased
### Changed (paper, TV2 part, after the second review of 10/12/2026)
* Table V lists only measures of published work (Ba et al., Cao et al.); the eight project-defined measures stay in the Holm family but are not reported.
* `experiments/analyze_tv2_followup.py`: power of the pooled Δτ (MDE at 80% power, column MDE in Table V), sensitivity of the pooled CI to the bootstrap SE,
  decomposition of the gap between Table IV (+0.08) and Table V (+0.17), and the RQ3 meta-regression on six system characteristics (new Table VIII).
* `experiments/make_tv2_paper_assets.py` also writes the English tables and numbers (`--paper-en`).

### Changed (consistency and tooling)
* Undefined cases return NaN: `MS_mt` (no valid mutant), `MS_mt_rel` (nothing killable), `MR_div` (no mutation data) and
  `top10_precision` (all fault scores tied). `MR_div` with a single MR stays 0.0.
* `C_common` now subclasses `C_pair` (same quantity, previously a copy). `evaluate_all(..., include_bound=True)` adds
  `max_attainable_tau`. `MetaMetric.func` is typed; `mteval.metrics.base.Telemetry` documents the telemetry keys.
* Tooling: ruff (correctness rules) and mypy are configured and run in CI; all findings fixed (unused imports and
  variables, missing `Optional`s, an unreachable-source guard in `PyTracer`).
* Tests: golden values for the meta-metrics, an MC test that mirrors the authors' artifact rule, a scale test, and NaN cases.
* README: pytest instructions and the real metric count; placeholder author removed from `pyproject.toml`.

### Added
* **Provenance for every metric and meta-metric.** `register_metric(..., source=...)` and `MetaMetric(..., source=...)`
  take a `mteval.provenance.Source` (citation, definition, `fidelity`: faithful / adapted / standard / novel, and
  `verified`: original-code / paper / library / none). Citations live in `mteval/references.py`; `docs/REGISTRY.md` and
  `mteval metrics` show them, and `tests/test_registry.py` rejects a registration without one. Registering a metric
  name twice now raises.
* Audit against the papers and the authors' code (2026-11-25): MC (Ba et al.) matches the artifact's `diff_cov()` and
  Table 5's CV; k-MR (Fu et al.) matches the paper's Defs. 4-5; distance correlation, partial Spearman, McFadden gain,
  Somers' D, A12 and AUC match reference libraries. Not verifiable: Cao et al. 2013 distances and the Xie et al. MR
  diversity formula (paper unreadable / artifact incomplete); their entries say so. `C_gain`, `C_common`, `C_pair`,
  `C_sub`, `C_random`, `C_diff_entropy`, the `ED_*`, `D_*`, `A_comp` and the diagnostic rates are this project's own.

### Fixed
* `concordance_ratio` took seconds at n ~ 200 (`scipy.stats.somersd`); it now uses tau-b and runs in ms, same values.
* `partial_corr` returns 0.0 instead of clipped noise when the control variable is collinear with x or y.
* Docs no longer attribute `C_gain`/`C_common`/... to Ba et al.; `C_hit_diff` is described as hit-count *differential* MC.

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
