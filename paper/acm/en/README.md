# Paper — ACM format (acmart sigconf, English)

`main.tex` holds the class, fonts, packages, title and authors; the text comes from [`../../content/en/`](../../content/en/) and [`../../content/references.bib`](../../content/references.bib).

- `nonacm` hides the ACM rights block, CCS concepts and reference format; replace it with the venue's settings when submitting.
- The shared abstract's `IEEEkeywords` block becomes ACM `\keywords`.

```bash
make pdf            # latexmk -pdf (pdfLaTeX + BibTeX)
tectonic main.tex   # also works
```
