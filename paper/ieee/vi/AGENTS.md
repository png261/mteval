# AGENTS.md

Guidance for AI coding agents working in `paper/ieee/vi/` (IEEEtran format, Vietnamese).

- Only format-specific parts live here: `main.tex` (class, fonts, packages, title, authors) and `tv2-preview.tex`. The text is in `../../content/vi/`; edit it there (see `../../content/AGENTS.md`).
- Template: `IEEEtran` conference (bibliography style `IEEEtran`). Keep it; do not switch class without asking.
- Keep the source pdfLaTeX-compatible (T5 + babel vietnamese): arXiv builds with pdfLaTeX, so do not add XeLaTeX-only packages. Local builds use tectonic (`../../../build-pdf.sh`); check an arXiv upload with `make pdf` too.
- `main.pdf` is a committed snapshot built locally with `../../../build-pdf.sh` (there is no CI build); rebuild it after changing the content.
