# AGENTS.md

Guidance for AI coding agents working in `paper/ieee/vi/` (IEEEtran format, Vietnamese).

- Only format-specific parts live here: `main.tex` (class, fonts, packages, title, authors) and `tv2-preview.tex`. The text is in `../../content/vi/`; edit it there (see `../../content/AGENTS.md`).
- Template: `IEEEtran` conference (bibliography style `IEEEtran`). Keep it; do not switch class without asking.
- Compile with pdfLaTeX (T5 + babel vietnamese). Do not switch to XeLaTeX: arXiv builds with pdfLaTeX.
- `main.pdf` is a committed snapshot built by CI; do not commit a locally built PDF.
