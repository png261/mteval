# AGENTS.md

Guidance for AI coding agents working in `presentations/final_report/` (final presentation source).

- Theme: HUST_Beamer (`beamerthemeHUST.sty` and the three PNGs); do not edit the theme. Needs XeLaTeX (fontspec).
- Layout: `sections/NN-name.tex` holds only `\section` and `\input` lines; one slide per file in `sections/NN-name/K-name.tex`; `00-title`, `90-closing`, `99-backup` stand alone. Add a slide as a new file plus one `\input` line.
- Use the drawing components of the theme (`slidebody`, `box`, `chip`, `takeaway`, `\fB`/`\fN`); see the template `main.tex` in HUST_Beamer for examples.
- `components.tex` adds the canvas, text blocks, tables and plots shared by the slides; example: `sections/01-problem/1-context.tex`. In a plot, the mark and its label read the same number.
- Use the terms of `../../paper/content/README.md` "Thuật ngữ (glossary)" (English: `../../paper/content/en/README.md`).
- Numbers come from `../../code/experiments/full_v1/results*/` and `../../code/experiments/tv2_v5/results/` (committed results); cite only entries in `../../paper/content/references.bib`. Do not invent results or citations; mark gaps with `\TODO{}`.
- `tectonic main.tex` builds this deck; copy `main.pdf` to `../final_report.pdf`, the submitted PDF; sources stay here.
