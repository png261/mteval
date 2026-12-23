# Paper — IEEEtran format (Vietnamese)

`main.tex` holds the class, fonts, packages, title and authors; the text comes from [`../../content/vi/`](../../content/vi/) and [`../../content/references.bib`](../../content/references.bib).
`main.pdf` (final version, drafting notes hidden) is committed for team members without LaTeX; it is a snapshot built locally with `tectonic main.tex`.

```bash
tectonic -X compile main.tex   # local preview (XeTeX)
make pdf                       # latexmk -pdf (pdfLaTeX, as arXiv): needs TeX Live with vntex
make arxiv                     # self-contained source tarball for arXiv (content copied next to main.tex)
```

The bibliography uses `IEEEtran-vi.bst` (IEEEtran.bst with "và cộng sự" instead of "et al.", and DOIs printed) and `bstctl.bib` (more than 3 authors → first author + "và cộng sự"), as the course guide (III.1.3) asks.

