# AGENTS.md

Guidance for AI coding agents working in `paper/draft/arxiv-short/`.

- Vietnamese arXiv short paper (≈4 pages), structure follows RCAEval and `paper_outline.pdf`.
- Text lives in `sections/NN-name/*.tex` (one subsection per file); `sections/NN-name.tex` holds only `\section`, `\label` and `\input` lines. Add new parts as new files. See README.md "Working together".
- Use the terms in README.md "Thuật ngữ (glossary)"; one name per concept.
- Keep the `tomtat` blocks until a section is written; remove a block only when its points are covered.
- Template: `IEEEtran` conference (bibliography style `IEEEtran`). Keep it; do not switch class without asking.
- Compile with pdfLaTeX (T5 + babel vietnamese). Do not switch to XeLaTeX: arXiv builds with pdfLaTeX.
- Results, counts and table cells come from `../../../code/experiments/outputs/`; cite only entries in `references.bib`. Mark anything unverified with `\TODO{}`.
