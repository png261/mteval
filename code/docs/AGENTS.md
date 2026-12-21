# AGENTS.md

Guidance for AI coding agents working in `code/docs/`.

- `REGISTRY.md` is generated: run `python tools/docs/generate_registry_reference.py` from `code/`; CI fails if it is stale. Do not hand-edit it.
- Other files (protocol, metrics, dataset spec, quality gate) are hand-written; keep numbers consistent with the README and measured results.
- Only documentation about the repository (specs, protocol, schema, reproduction, release metadata). No plans, TODO lists or course reports: they do not go into the official repo (`mteval-bench/mteval`), which mirrors `code/`.
