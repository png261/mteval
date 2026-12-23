# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex, ...) working in `code/`. `CLAUDE.md` imports this file.

## Project

MTEval: a framework and benchmark for meta-evaluating metamorphic-testing (MT) adequacy criteria. It registers many adequacy metrics, scores them against ground-truth fault detection (kill matrices) with meta-metrics, and audits datasets. Python >=3.10, CLI entry point `mteval` (typer).

## Commands

```bash
pip install -e ".[dev]"                      # setup (a .venv exists in the repo root)
pytest -q                                    # all tests
pytest tests/metrics/test_x.py::test_name -q # single test
ruff check mteval tests tools experiments    # lint (correctness rules only)
mypy                                         # typecheck (files = mteval)
python tools/docs/generate_registry_reference.py          # regenerate docs/REGISTRY.md
python tools/docs/generate_registry_reference.py --check  # what CI runs; fails if stale
mteval metrics                               # list registered metrics
mteval dataset audit <path>                  # dataset quality audit
```

CI (.github/workflows/tests.yml) runs ruff, mypy, pytest and the registry `--check` on Python 3.10-3.12. Line length is 140.

## Architecture

- `mteval/metrics/<group>/<metric>.py`: one adequacy metric per module, a class subclassing `BaseAdequacyMetric` and decorated with `@register_metric(name, category=, source=)`. Metrics read a *telemetry* mapping (typed in `metrics/base.py`: `lines`/`branches` of shape (n_pairs, 2, n_lines) with arm 0 = source, arm 1 = follow-up; `kill_matrix`/`crash_matrix` (n_mutants, n_pairs); `distances`; `mr_ids`...) and return NaN with a warning when a needed key is absent. Shared helpers go in the group's `_*.py`, never in another metric's file.
- `mteval/provenance.py` / `references.py`: every shipped metric must declare a `Source` (paper, faithful/adapted, verification) or `novel()`. `tests/test_registry.py` enforces this and the docstring template.
- `mteval/meta_metrics/<group>/`: pure functions (no I/O) registered via `register(MetaMetric(...))`; return a documented neutral value for degenerate input, not NaN. `meta_metrics/evaluate.py` drives scoring of metrics against fault data.
- `mteval/inference/`: pooling across subjects (random effects), bootstrap, Holm correction, reporting.
- `mteval/dataset/` (quality audit, template, Zenodo upload) and `mteval/data_loader/` (catalog, download, integrity, cache): dataset packages are memory-mapped NumPy (`elements.npz`, `distances.npz`, `sbfl_spectra.npz`) with manifests and hashes. `mteval/data/catalog.json` lists packages.
- `mteval/core/`: running subjects (runner, sandbox, inputs).
- `mteval/cli/`: typer apps are defined in `_app.py`; command modules register themselves on import.
- `experiments/`: paper/evaluation scripts (Defect4MR evaluation, dataset controls, paper tables); working outputs go to git-ignored `experiments/outputs/`; the results the paper uses are committed in `experiments/full_v1/results*/` and `experiments/tv2_v5/results/`. `tools/`: maintainer scripts (build, publish, repro, docs). `docs/`: protocol, metric, dataset-spec and quality-gate docs. `factory/`: build-server scripts that produced the released dataset packages (see `factory/AGENTS.md`).

## Adding metrics (see ../CONTRIBUTING.md)

1. New module + class + `@register_metric` with `source`; docstring states the formula and paper (or "project-defined").
2. Import it in the group's `__init__.py` and export from `mteval/metrics/__init__.py`.
3. Add a test under `tests/` (mirrors package layout), preferring hand-computed expected values.
4. Regenerate `docs/REGISTRY.md` (CI fails if stale). Same flow for meta-metrics.

## Conventions

- Use scipy / statsmodels / rapidfuzz rather than hand-written statistics.
- Publishing scripts read `ZENODO_TOKEN` from the environment; never commit credentials.
- Dataset audit distinguishes hard *errors* (integrity, structure, impossible kills) from measured *warnings* (crash-contaminated kills, unreachable mutants, common-path blindness); it is not a pass/fail rating.
