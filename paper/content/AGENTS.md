# AGENTS.md

Guidance for AI coding agents working in `paper/content/` (the paper's text, used by every format).

- `vi/` is the source of truth; mirror each change in the file with the same path in `en/` (rules in `en/README.md`).
- Text lives in `sections/NN-name/*.tex` (one subsection per file); `sections/NN-name.tex` holds only `\section`, `\label` and `\input` lines. Add new parts as new files. See README.md "Working together".
- Keep the content format-neutral: no class-specific commands (IEEEtran, acmart) here; format differences go in the format's `main.tex`. The abstract keeps `abstract` + `IEEEkeywords`; each format maps them.
- Use the terms in README.md "Thuật ngữ (glossary)"; one name per concept.
- Keep the `tomtat` blocks until a section is written; remove a block only when its points are covered.
- Results, counts and table cells come from `../../code/experiments/full_v1/results*/` and `../../code/experiments/tv2_v5/results/` (committed results); cite only entries in `references.bib`. Mark anything unverified with `\TODO{}`.
- After an edit, build every format (`../ieee/vi`, `../ieee/en`, `../acm/en`, `../lncs/en`, `../elsevier/en`, `../arxiv/en`).
