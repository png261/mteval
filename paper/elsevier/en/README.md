# Paper — Elsevier journal (elsarticle), English

`main.tex` holds the class, fonts, packages, title and authors; the text comes from [`../../content/en/`](../../content/en/) and [`../../content/references.bib`](../../content/references.bib).

Journals such as JSS or IST. `preprint,12pt` is the review layout (one column, long); switch to `5p,times` for the two-column final layout. Set `\journal{...}` to the target journal.

```bash
make pdf            # latexmk -pdf (pdfLaTeX + BibTeX)
tectonic main.tex   # also works
```
