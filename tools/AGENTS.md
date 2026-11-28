# AGENTS.md

Guidance for AI coding agents working in `code/tools/`.

Maintainer scripts: `build/`, `publish/`, `repro/`, `docs/`.

- Publishing scripts read `ZENODO_TOKEN` from the environment; never hard-code or commit credentials.
- Do not run `publish/` scripts without explicit approval: they upload to Zenodo.
