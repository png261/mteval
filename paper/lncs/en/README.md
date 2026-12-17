# Paper — Springer LNCS (llncs), English

`main.tex` holds the class, fonts, packages, title and authors; the text comes from [`../../content/en/`](../../content/en/) and [`../../content/references.bib`](../../content/references.bib).

Springer conferences (LNCS, CCIS). Bibliography style `splncs04`; the corresponding authors are marked with ✉ (`\Letter`). Check the venue page limit (often 12–16 pages without references).

```bash
make pdf            # latexmk -pdf (pdfLaTeX + BibTeX)
tectonic main.tex   # also works
```
