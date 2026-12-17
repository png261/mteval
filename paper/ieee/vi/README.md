# Paper — IEEEtran format (Vietnamese)

`main.tex` holds the class, fonts, packages, title and authors; the text comes from [`../../content/vi/`](../../content/vi/) and [`../../content/references.bib`](../../content/references.bib).
`main.pdf` (drafting version, notes visible) is committed for team members without LaTeX; it is a snapshot built locally with [`../../../build-pdf.sh`](../../../build-pdf.sh) (tectonic).

```bash
tectonic -X compile main.tex   # local preview (XeTeX)
make pdf                       # latexmk -pdf (pdfLaTeX, as arXiv): needs TeX Live with vntex
make arxiv                     # self-contained source tarball for arXiv (content copied next to main.tex)
```

The bibliography uses `IEEEtran-vi.bst` (IEEEtran.bst with "và cộng sự" instead of "et al.") and `bstctl.bib` (more than 3 authors → first author + "và cộng sự"), as the course guide (III.1.3) asks.

`tv2-preview.tex` previews only the TV2 part; see [`../../content/vi/README_TV2.md`](../../content/vi/README_TV2.md).
