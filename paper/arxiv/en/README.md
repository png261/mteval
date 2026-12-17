# Paper — arXiv preprint (one-column article), English

`main.tex` holds the class, fonts, packages, title and authors; the text comes from [`../../content/en/`](../../content/en/) and [`../../content/references.bib`](../../content/references.bib).

Plain one-column layout for an arXiv-only upload. For the upload, copy the content next to `main.tex` as in `../../ieee/vi/Makefile` (target `arxiv`).

```bash
make pdf            # latexmk -pdf (pdfLaTeX + BibTeX)
tectonic main.tex   # also works
```
