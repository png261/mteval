# AGENTS.md

Guidance for AI coding agents working in `paper/acm/en/`.

- Only `main.tex` lives here (acmart sigconf: class, fonts, packages, title, authors). The text is in `../../content/en/`; edit it there (see `../../content/AGENTS.md`).
- When the shared content needs a new package or macro, add the package here and in every other format; put macros in `../../content/en/macros.tex`.
- Keep the `nonacm` option until a venue is chosen; then set `\acmConference`, `\setcopyright` and the CCS concepts from the venue's instructions.
- Do not load `amssymb` (clashes with acmart's newtxmath).
