# MTEval — paper content (English)

English version of the Vietnamese content in [`../vi`](../vi): same structure and the same file names. Used by every English format (`../../ieee/en`, `../../acm/en`, `../../lncs/en`, `../../elsevier/en`, `../../arxiv/en`).

## Rules

- **The Vietnamese paper is the source of truth.** Change numbers, claims and citations there first, then mirror the change in the file with the same path here.
- Numbers use a decimal point and a thousands comma (`0.16`, `52,092`); the Vietnamese paper uses the opposite.
- `../references.bib` and the figure PDFs that have no text to translate (`fig3-rq2-trend.pdf`) are shared with `../vi`; the formats find them through `\graphicspath`.
- `tables/tv2-numbers.tex` and the `tables/table*-tv2-*.tex` files are generated together with the Vietnamese ones (decimal points, thousands commas); do not edit them by hand:
  `cd code && python experiments/make_tv2_paper_assets.py` (inputs: `code/experiments/tv2_v5/results`, see its README).
- `figures/fig1-overview.pdf` is built from `figures/fig1-overview-src.tex` (standalone TikZ).
- Use the glossary of `../README.md` with these English terms: test pair, test suite, source / follow-up input, side, measure, adequacy criterion, differential coverage, MR-aware, data package, ground truth, valid pair, MR combination, pooled.

## Build

Build a format: `../../ieee/en`, `../../acm/en`, ... (see `../../README.md`).
