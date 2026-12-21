# AGENTS.md

Guidance for AI coding agents working in `paper/`.

The research paper: one shared content folder, one folder per format.

- Layout: `content/` (text, tables, figures, macros, `references.bib`; `vi/` is the source of truth, `en/` mirrors it) and format folders `<type>/<language>/` (`ieee/vi`, `ieee/en`, `acm/en`, `lncs/en`, `elsevier/en`, `arxiv/en`) that hold only `main.tex` (class, fonts, title, authors).
- Edit text only in `content/`; never copy it into a format folder. After an edit, build every format.
- Numbers and tables must come from [../code/experiments/](../code/experiments/); cite papers stored in [../references/](../references/).
- Do not invent results or citations. Mark anything unverified as TODO.
