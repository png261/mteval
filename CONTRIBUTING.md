# Contributing

## Setup

The Python project lives in `code/`; run everything from there.

```bash
cd code
pip install -e ".[dev]"
pytest -q
```

## Layout

| Path | What lives there |
|---|---|
| `mteval/metrics/<group>/<metric>.py` | one adequacy metric per module |
| `mteval/meta_metrics/<group>/<meta_metric>.py` | one meta-metric per module |
| `mteval/inference/` | pooling, bootstrap, multiple testing, reporting |
| `mteval/data_loader/` | downloading and verifying datasets |
| `mteval/dataset/` | building, auditing and publishing datasets |
| `tests/` | mirrors the package layout |
| `tools/` | maintainer scripts (build, publish, repro, docs) |

## Add an adequacy metric

1. Create `mteval/metrics/<group>/<name>.py` with one class that subclasses `BaseAdequacyMetric`.
   Put shared helpers in a `_*.py` module of the group, never in another metric's file.
2. Decorate it with `@register_metric("NAME", category="...", source=...)`. `source` says where the metric comes from:
   a `Source` from `mteval/references.py` (cite the paper, say `faithful` / `adapted` and what you compared it with,
   preferably the authors' code) or `novel()` if it is new. The test suite fails without it. The docstring must state the
   formula and the paper it comes from (or say that it is project-defined).
3. Import the module in the group's `__init__.py`, and export the class in `mteval/metrics/__init__.py`.
4. Add a test under `tests/metrics/`. Prefer hand-computed expected values over re-implementations.
5. Regenerate the registry reference: `python tools/docs/generate_registry_reference.py`.

## Add a meta-metric

1. Create `mteval/meta_metrics/<group>/<name>.py` with a pure function (no I/O, no globals) that
   returns a documented neutral value for degenerate input instead of NaN.
2. Register it at the bottom of the module with `register(MetaMetric(...))`
   (name, group, `lambda s, f, z: ...`, `higher_is_better`, `needs_sizes`, description).
3. Export it from the group's `__init__.py` and add a test under `tests/meta_metrics/`.
4. Regenerate the registry reference.

## Rules

* Use scipy / statsmodels / rapidfuzz instead of hand-written statistics.
* `tests/test_registry.py` enforces the template; CI also fails if `docs/REGISTRY.md` is stale.
* Never commit credentials. Publishing scripts read `ZENODO_TOKEN` from the environment.
* New experiment outputs are not committed (`code/experiments/outputs/` is git-ignored; a few result files of earlier runs are still tracked there, see its README). Results used by the paper are committed under `code/experiments/full_v1/results*/` and `code/experiments/tv2_v5/results/`.
