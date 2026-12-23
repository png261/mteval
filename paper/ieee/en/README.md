# Paper — IEEEtran format (English)

`main.tex` holds the class, fonts, packages, title and authors; the text comes from [`../../content/en/`](../../content/en/) (figure PDFs without text from `../../content/vi/`) and [`../../content/references.bib`](../../content/references.bib).

```bash
latexmk -pdf main.tex        # pdfLaTeX + BibTeX, as on arXiv
tectonic -X compile main.tex # also works
```

For an arXiv upload, copy the content next to `main.tex` as in `../../ieee/vi/Makefile` (target `arxiv`). There is no CI build; `main.pdf` is built locally and committed.
