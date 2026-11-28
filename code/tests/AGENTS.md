# AGENTS.md

Guidance for AI coding agents working in `code/tests/`.

- Tests mirror the package layout; prefer hand-computed expected values.
- Run from `code/`: `pytest -q` or `pytest tests/<file>::<test> -q`.
- `tests/test_registry.py` enforces provenance and docstring rules for every metric.
