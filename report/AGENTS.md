# AGENTS.md

Guidance for AI coding agents working in `report/` (full term-paper report): `vi/` (Vietnamese, reference) and `en/` (English translation); the same rules apply to both, paths below are inside either folder.

- Edit `vi/` first, then mirror the change in the same file of `en/`; both must build (`tectonic main.tex` in each folder).

- Template: HUST graduation thesis template (ENG VER). Its preamble lives in `preamble.tex`; mark own changes with `[MTEval]`. Page layout, heading sizes and the >3-author rule ("và cộng sự" in `vi/`, "et al." in `en/`) follow the course guide (III.1.2, III.1.3); do not change them.
- Layout: `frontmatter/` (cover, topic, preface, pledge, abbreviations, abstract, duty roster); `chapters/NN-name.tex` holds only `\chapterhead`, `\label`, the chapter intro and `\input` lines; text goes in `chapters/NN-name/K-name.tex`, one subsection per file; `appendix.tex` + `appendix/`, one appendix per file. Add new parts as new files.
- Keep the `tomtat` blocks and `\TODO{}` until a part is written. Each group of subsections needs at least two (course guide III.1.2).
- Use the terms of `../../paper/content/README.md` "Thuật ngữ (glossary)" (English: `../../paper/content/en/README.md`).
- Numbers come from `../../code/experiments/full_v1/results*/` and `../../code/experiments/tv2_v5/results/` (committed results); cite only entries in `../../paper/content/references.bib`. Do not invent results or citations; mark gaps with `\TODO{}`.
- Build with `tectonic main.tex` in `vi/` and `en/` (there is no CI build); keep the `iftex` font block working for pdfLaTeX too.
