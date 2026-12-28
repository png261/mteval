# Changelog

## Unreleased
### Added (28/12/2026, M4–M5 score files)
* `experiments/full_v1/scores_check_20261227/crosscheck_QuangAnh/`: cross-check of the 99 primary score files on a separate copy
  (not the V1.1 tool). No file-level issue; 36 of 396 tau_b values differ from the published ones, all for Z3, whose files hold the
  ground truth from before the fix of 20/12/2026.
* `scores_check_20261227/z3_scores_96/`: the 9 corrected Z3 files (m = 3); with them all 396 values equal the published ones.
* Report, both languages: new Appendix E on the check of the raw score files.
* `crosscheck_QuangAnh/mr_check.csv`: the MR lists of all score files match the 11 Zenodo packages (SHA-256 equal to the catalog).
### Changed (24/12/2026, final submission)
* Paper abstract, both languages: 249 words (the abbreviations MS, CI and MC are introduced in the body, not in the abstract).
* Report, both languages: the cover, the pledge and the topic page carry the date of the final submission, 24/12/2026.
### Added (24/12/2026, supplementary literature search)
* `references/literature_search_2026-12-24.csv`: the OpenAlex query repeated on IEEE Xplore (22 records, all already screened) and the
  ACM Digital Library (25 records, 7 new); none of the 7 new records meets the condition. Stated in `references/README.md`, the
  novelty matrix, Section 2.1 of the report, slide 1.4 and the source of the paper appendix (which the paper PDF does not include). Scopus is not searched (no access).
### Added (23/12/2026, after the review of the third submission)
* `experiments/full_v1/review3_checks.py` (`results/meta_v3/review3_checks.csv`): mean τ_b of branch coverage at k = 100
  (0.09 [0.05; 0.14]), Holm over the 19 changes of RQ2 (BCMD pooling: p = 0.32), RQ1 with the seven SIR programs as one unit
  (MC +0.09 [-0.05; +0.23]), Holm of the cross-check under several families, spread of the mutation score per system.
* `experiments/full_v1/kmr_source_overlap.py` (`results/meta_v3/kmr_source_overlap.csv`): source inputs with ≥ 2 and ≥ 3 MRs in the
  suites of the main analysis. A suite of 100 pairs has 0.8 to 6.0 such inputs with two MRs and fewer than 0.2 with three.
* Per-suite scores in the repository: `results/scores_main_k100.csv.gz` and `results_combo/scores_pooling_m1.csv.gz`
  (`pack_scores.py`). `per_system_test.py` and `pooling_m1.py` read them when no score chunks are present, so the 9 of 36 tests
  and the pooling analysis can be recomputed from a clone (`REPRODUCE.md`, section 2).
### Changed (23/12/2026, after the review of the third submission)
* Paper: the verdict on k-MR is limited to suites that draw pairs independently per MR; RQ1 reports the cross-check result against
  line coverage (+0.18, Holm 0.085 over 17 measures) and why it is not relied on; branch coverage is recommended as a cheap starting
  point with its own τ_b of 0.09 stated; the pooling result of RQ2 is called exploratory (Holm p = 0.32); threats add SIR as one unit,
  the replies to Chen et al. (ASE 2020) and Zhang et al. (ICST 2019), both system counts (133 and about 28) and the status of
  `results_combo`; abstract cut to about 250 words; the search appendix says when the search was run and that all 30 close records
  were judged by abstract.
* Report (vi, en): the same changes; a new table of source inputs by number of MRs (Section 5.5); the cross-check summary no longer
  says it "confirms" RQ1; final submission date 24 December; the Vietnamese report uses a decimal point and a thousands comma
  throughout and one translation of "seeded fault" (lỗi cài sẵn).
* Slides 3.5, 4.2, 4.9 and 5.1: k-MR scope, τ_b of branch coverage, both system counts.
* Root files: group code KHMT-05 (as on the report cover and slides); `CONTRIBUTIONS.md` (links for every member, who wrote the
  report and slides, minimal-mutant result, five SIR programs compared cell by cell); `references/` (search log, novelty matrix);
  `README.md`; `REVIEW_RESPONSE.md` (section 6); `evidence/README.md` (rows 21-27); `code/INSTALL.md` (Python versions used).
### Added (23/12/2026, factory image)
* The factory image is published as a package of this repository (`ghcr.io/png261/mteval-factory:v1.0`, copied by digest from
  `ghcr.io/mteval-bench/mteval-factory:v1.0`) by the workflow `.github/workflows/factory-image.yml`.
* `factory/release_v1/sir/rebuild_check.sh [SUBJECT] [--smoke|--full]`: the package is chosen on the command line (only tcas is
  scripted), `--smoke` tests the image and the pipeline in a few minutes, and `IMAGE=...` pulls the published image instead of
  building it. The workflow runs the smoke test on every change of the factory folder.
### Changed (23/12/2026, image name and wording)
* The image that rebuilds the dataset packages is now `ghcr.io/png261/mteval-dataset-builder:v1.0` and
  `ghcr.io/mteval-bench/mteval-dataset-builder:v1.0` (was `mteval-factory`; same digest). The packages with the old name were removed on 23/12/2026.
* Paper and report, both languages: the RQ2 pooling and allocation results are labelled exploratory where they are first stated;
  the criterion on MS of 0 or 100% in the table of checks is scoped to the suites sampled for the check (2 of 300 tot_info suites reach
  100% in the main run); the SIR-as-one-unit check says it cannot be applied to k-MR and TSDm; the abstract says that fixing size, not
  the protocol in general, changes the correlations most; the acknowledgment no longer says every number was regenerated;
  `paper/content/en/abstract.txt` matches the current abstract.
### Fixed (23/12/2026, numbers in the text)
* RQ1 (paper and report, both languages): the lowest mean $\tau_b$ at k = 100 is 0.01 (TSDm), not 0.02 (Table of RQ1: 0.01 [-0.03; 0.06]).
* RQ2 (paper and report, both languages): the sentence "only the effect of size is certain; the other CIs contain 0" contradicted its
  table. It now says that three of the 19 unadjusted CIs exclude 0 and none remains after Holm (`results/meta_v3/review3_checks.csv`).
### Fixed (23/12/2026, review of all Markdown files)
* Stale or wrong statements in the documentation: `code/README.md` (a script that no longer exists, the citation entry, the CLI form of
  `dataset download`, `C_sub` and `C_diff_entropy`, "certified" wording), the folder READMEs and `AGENTS.md` rules (where numbers come
  from, no CI build of the PDFs, status of the deliverables, layout of `paper/content`), `references/README.md` (four cited papers
  added), `research/README.md` (133 systems), `evidence/README.md` (which rows still need the data packages; mean τ_b of TSDm is 0.01),
  test counts, and status notes on three design documents in `code/docs/`.
* `.gitignore` now ignores `code/experiments/outputs/` (the old pattern did not match); `code/experiments/outputs/README.md` says which
  tracked files there come from earlier runs.
### Removed (23/12/2026)
* The 12 PDFs of other authors' papers in `references/`: most may not be redistributed. `references/README.md` now links each paper
  by its DOI. The files remain in the git history.
### Removed (20/12/2026)
* `mteval.gatekeeper` (CLI `mteval gatekeeper`, SARIF summary) and `mteval.noether`: unvalidated default thresholds, not used by the
  paper or the experiments (review comment 24). The Defect4MR pattern labels in the data are kept.
### Changed (20/12/2026)
* `references.bib`: DOIs for the four arXiv preprints, Holm 1979 (JSTOR) and Chen et al. 1998 (its arXiv posting).
### Added (20/12/2026)
* Equivalent mutants: `experiments/full_v1/equivalent_mutants.py` compares the optimised code of every mutant with the original. 230 of the
  44,403 mutants are equivalent and none of them is killed, so the mutation score does not change (`results/equivalent/`).
### Fixed (20/12/2026)
* Z3: the ground truth no longer counts kills on SAE pairs, as the paper states (96 killed mutants instead of 125). All tables that use Z3
  were recomputed. BCMD no longer helps on any system, 9 of 36 tests within systems are significant, and pooling MR combinations now changes
  BCMD by +0.26 [+0.06; +0.47]. The answers to RQ1 stay the same.
### Added (TV2, after the review of 15/12/2026)
* `experiments/tv2_v5/`: committed results behind Table V, Table VIII and the Mantel-Haenszel odds ratio, with `check_tables.py`
  (recomputes every pooled number from the per-system CSV files), provenance and reproduction commands; a tcas rerun from the committed
  code matched all 704 result rows exactly. `make_tv2_paper_assets.py` now runs from these results and writes English numbers with
  thousands commas.
* Report: Sections 3.3 (statistical methods), 5.2 (differential and distance measures), 5.4 (meta-metrics and their audit) and 6.5
  (cross-check analysis; Section 6.6 since 20/12/2026). Slides: 3.5 and 4.6-4.8, as numbered then (cross-check method, results, mechanism, meta-metric audit).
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

- `code/Dockerfile` (analysis image): pinned `python:3.12-slim` digest and the exact package versions of the paper run
  (`tools/repro/requirements-frozen.txt`, from `experiments/full_v1/results/pip_freeze.txt`); reads packages from
  `MTEVAL_DATA_DIR=/data`; runs `tools/repro/reproduce_all.sh --quick` by default.
- `factory/release_v1/Dockerfile`: the toolchain of `dc_sqlite` (gcc 11.4, gcovr 6.0, clang 15.0.7, Mull 0.34.2)
  pinned by digest and checksum, for amd64 and arm64; `sir/rebuild_check.sh` + `release/compare_rebuild.py` rebuild
  tcas from the SIR source and compare it cell by cell with the published package (results in the factory README).
- `tools/repro/reproduce_all.sh` rewritten (`--quick`: CI checks, tcas and tot_info validated and audited, tcas
  evaluation rerun; `--full`: all 11 subjects) and `tools/repro/compare_results.py` (rerun vs committed `tau_all.csv`).
- JSON Schemas of the package files (`docs/schema/v1/`), tested with `jsonschema` (new dev dependency).
- `docs/release_v1/croissant.json` (Croissant 1.0, generated by `tools/publish/make_croissant.py`).
* **Schema check for published packages.** `mteval dataset validate` applies the invariants of
  `docs/PACKAGE_SCHEMA_v1.md` to every `mteval-package/1` package (`mteval/dataset/schema_v1.py`): counts, pair ids,
  Input encoding, MR ids, clean statuses, kills/crashes/timeouts on valid pairs only (mutants and seeded faults), the
  control build, coverage indices, and `expected_metrics.json` recomputed (`--skip-expected` skips it). These checks
  ran only on the build server before (`factory/release_v1/release/check_package.py`); they now run in CI on a
  hand-built package. Checked against the published tcas and tot_info packages.
* `docs/REPRODUCIBILITY.md` rewritten for the v1 release: the 11 Zenodo packages, validate and audit, the commands
  of the paper run (`experiments/full_v1`), its cost, and the known gaps. Removed the instructions for TVM, CVC4 and
  the SBFL spectra (not in v1) and the outdated badges and test counts.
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

- `docs/release_v1/CITATION.cff`: the 8 authors, version, date, DOI and licence of Zenodo record 24424157; Ba et al.
  is now the ISSTA 2026 article.
- `mteval dataset validate` (schema v1): reports non-object records instead of raising; requires branch and function
  arrays, integer coverage indices, one `expected_metrics.json` row per (MR, suite 1-10) with every numeric field, and
  `population.json` consistent with `counts`; rejects unknown declared schema versions; accepts the factory status
  `nondet_or_status` (154 pairs in z3). Checked on 9 published packages (all but SQLite and DuckDB).
- `to_schema_v1.py` records pair-generation seed 20261123 for tcas (the seed that reproduces its pairs), not 20261124.
- `tools/repro/environment.yml` pinned numpy<2, while the paper ran on numpy 2.5.5; it now installs the frozen versions.
- `docs/ARTIFACT_EVALUATION.md` rewritten: it claimed checks, timings and badges that did not hold.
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
  `factory/` and `scripts/` became `tools/{build,publish,repro}` (the present `code/factory/`, with the build-server scripts of the released packages, was added later).
* Tests mirror the package layout.
* `experiments/outputs/` is no longer tracked (a few result files of earlier runs were added there again later; see its README).

### Security
* Removed a hard-coded Zenodo API token from the maintenance scripts; they now read `ZENODO_TOKEN`.
  The token remains in the git history; the account owner confirmed on 2026-12-20 that it has been revoked.

### Removed
* Duplicate Kendall / Spearman / Holm implementations (single copy in `mteval.meta_metrics`).
