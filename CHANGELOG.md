# Changelog

## Unreleased

### Changed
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
