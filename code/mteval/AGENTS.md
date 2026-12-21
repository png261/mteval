# AGENTS.md

Guidance for AI coding agents working in `code/mteval/` (the Python package).

See [../AGENTS.md](../AGENTS.md) for architecture and commands.

- One adequacy metric per module under `metrics/<group>/`, registered with `@register_metric(..., source=)`; meta-metrics are pure functions under `meta_metrics/`.
- Every metric needs a `Source` (paper, fidelity, verification) or `novel()`; update `docs/REGISTRY.md` via the generator.
- Keep `mypy` clean (`files = mteval`), line length 140.
