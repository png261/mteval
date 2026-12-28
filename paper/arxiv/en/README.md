# Paper — arXiv preprint (one-column article), English

`main.tex` holds the class, fonts, packages, title and authors; the text comes from [`../../content/en/`](../../content/en/) and [`../../content/references.bib`](../../content/references.bib).

Plain one-column layout for an arXiv-only upload. For the upload, `make arxiv` writes `mteval-arxiv.tar.gz` (sources, figures and `.bbl` in one folder, LaTeX comments removed).

```bash
make pdf            # latexmk -pdf (pdfLaTeX + BibTeX)
tectonic main.tex   # also works
```
