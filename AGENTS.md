# AGENTS.md

Guidance for AI coding agents working in this repository (MTEval, group KHMT-05, topic KH-01).

## Layout

- `references/` – list of the papers used, by DOI, with the search log and the novelty matrix (Reference); no PDFs of other authors' papers
- `code/` – the `mteval` Python project (Code); see [code/AGENTS.md](code/AGENTS.md)
- `paper/` – the paper: shared `content/` and one folder per format and language, `paper/<type>/<language>/` (Paper)
- `report/` – full term-paper report required by the course guide (Report)
- `presentations/` – slides (Presentation): progress decks `1st_report.pdf`, `2nd_report.pdf`; final deck `final_report.pdf` with its source in `presentations/final_report/`
- `evidence/` – table linking each claim of the paper to its data, script and verification status (Evidence)
- `research/` – follow-up research plan (Research)
- Root files: `LICENSE`, `CONTRIBUTING.md`, `CONTRIBUTIONS.md`, `AI_USAGE.md`, `CHANGELOG.md`, `README.md`, `REVIEW_RESPONSE.md`

## Rules

- Each folder has its own `AGENTS.md`; read the nearest one before editing there. `CLAUDE.md` files only import `AGENTS.md`: edit `AGENTS.md`, not `CLAUDE.md`.
- Run Python commands from `code/` (CI does the same).
- Build the PDFs (paper formats, report, final slides) locally with `tectonic main.tex` in the folder of each `main.tex`; there is no CI build for them. The final deck is then copied to `presentations/final_report.pdf`.
- Never commit secrets. The `.githooks/pre-commit` hook runs gitleaks; enable it with `git config core.hooksPath .githooks`.
- Do not work on `main` directly: use a branch and a pull request. Keep commits focused.
- Binary files (PDF) are added, not edited. Do not commit PDFs of other authors' papers; link them by DOI in `references/README.md`.
