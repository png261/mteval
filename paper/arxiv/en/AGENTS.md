# AGENTS.md

Guidance for AI coding agents working in `paper/arxiv/en/`.

- Only `main.tex` lives here (arXiv preprint (one-column article), English: class, fonts, packages, title, authors). The text is in `../../content/en/`; edit it there (see `../../content/AGENTS.md`).
- The shared abstract uses `abstract` + `IEEEkeywords`; `main.tex` maps `IEEEkeywords` to this class's keywords. Keep that mapping when changing the class options.
- When the shared content needs a new package or macro, add the package here and in every other format; put macros in `../../content/en/macros.tex`.
