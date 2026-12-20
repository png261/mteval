# Paper

The research paper: the content is written once in [`content/`](content/), and each format lives in `<type>/<language>/` with only a `main.tex` that uses it.

```
paper/
├── content/            # text, tables, figures, macros, references.bib
│   ├── vi/             #   Vietnamese (source of truth)
│   └── en/             #   English mirror
├── ieee/  {vi, en}     # IEEEtran conference
├── acm/   {en}         # ACM acmart sigconf
├── lncs/  {en}         # Springer LNCS
├── elsevier/ {en}      # Elsevier elsarticle (journal)
└── arxiv/ {en}         # one-column arXiv preprint
```

| Type | Vietnamese | English | Typical venues |
|:---|:---|:---|:---|
| IEEE (IEEEtran conference) | [`ieee/vi`](ieee/vi/) | [`ieee/en`](ieee/en/) | IEEE conferences (ICST, QRS, AITest, ...); `ieee/vi` is the arXiv version |
| ACM (acmart sigconf) | – | [`acm/en`](acm/en/) | ISSTA, FSE, ICSE companion, ... |
| Springer LNCS (llncs) | – | [`lncs/en`](lncs/en/) | Springer conferences (LNCS, CCIS) |
| Elsevier (elsarticle) | – | [`elsevier/en`](elsevier/en/) | Journals: JSS, IST, ... |
| arXiv preprint (one-column article) | – | [`arxiv/en`](arxiv/en/) | arXiv-only upload |

To add a format or language: new folder `<type>/<language>/` with a `main.tex` that sets `\input@path` and `\graphicspath` to `../../content/<language>/`, `\input{macros}`, `\input{sections/00-abstract}`, `\input{body}` and `\bibliography{../../content/references}` (copy `acm/en/main.tex`), then add it to the default targets of [`../build-pdf.sh`](../build-pdf.sh).

Build every format locally with `./build-pdf.sh` from the repository root (tectonic); there is no CI build for the PDFs.

The course deliverables are elsewhere: the full report in [`../report/`](../report/), the slides in [`../presentations/final_report/`](../presentations/final_report/).

## Final deliverables (course guide, section IV)

| # | Deliverable | Location | Status |
|:-:|:---|:---|:---|
| 1 | Full report (Báo cáo đầy đủ) | [../report/](../report/) | outline |
| 2 | Short report (Báo cáo tóm tắt, arXiv paper) | [ieee/vi/](ieee/vi/) and the other format folders | drafted |
| 3 | Slides (Slide trình bày) | [../presentations/final_report/](../presentations/final_report/) → `../presentations/final_report.pdf` | outline |
| 4 | Guides (Tài liệu hướng dẫn) | [../code/README.md](../code/README.md), [../code/docs/](../code/docs/) | exists |
| 5 | Source code + data | [../code/](../code/), Zenodo 10.5281/zenodo.24424157 | exists |
