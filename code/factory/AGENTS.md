# AGENTS.md

Guidance for AI coding agents working in `code/factory/`.

- Scripts that produced the released dataset packages (`release_v1/`: SIR and grep pipelines, large-tier wrappers, packaging and Zenodo upload). `release_v1/README.md` lists each script, the pinned inputs and the server layout they expect.
- They run on the build server (Docker image `dc_sqlite`, `$HOME/sir_build`, `$HOME/mc-validity`); ruff and pytest do not cover this folder. The only CI for it is `.github/workflows/factory-image.yml`, which publishes the factory image and runs `release_v1/sir/rebuild_check.sh tcas --smoke`.
- Keep them reproducible: a change that alters package contents must be stated in `release_v1/README.md` and in the package's own README/CHANGELOG.
- Never commit generated packages, server outputs or tokens; upload scripts read `ZENODO_TOKEN` from the environment.
