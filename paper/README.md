# Paper

The research paper: the content is written once in [`content/`](content/), and each format folder only holds a `main.tex` that uses it.

| Folder | What it is |
|:---|:---|
| [`content/`](content/) | Text, tables, figures, macros, bibliography; `vi/` (source of truth) and `en/` |
| [`ieee-vi/`](ieee-vi/) | IEEEtran conference, Vietnamese (arXiv version) |
| [`ieee-en/`](ieee-en/) | IEEEtran conference, English |
| [`acm-en/`](acm-en/) | ACM acmart sigconf, English (ISSTA, FSE, ICSE, ...) |
| [`lncs-en/`](lncs-en/) | Springer LNCS (llncs), English (Springer conferences) |
| [`elsevier-en/`](elsevier-en/) | Elsevier elsarticle, English (journals: JSS, IST, ...) |
| [`arxiv-en/`](arxiv-en/) | One-column article, English (arXiv-only preprint) |

To add a format: new folder `<format>-<lang>/` with a `main.tex` that sets `\input@path` and `\graphicspath` to `../content/<lang>/`, `\input{macros}`, `\input{sections/00-abstract}`, `\input{body}` and `\bibliography{../content/references}` (copy `acm-en/main.tex`), then add a CI job.

The course deliverables are elsewhere: the full report in [`../report/`](../report/), the slides in [`../slide/`](../slide/).

## Final deliverables (course guide, section IV)

| # | Deliverable | Location | Status |
|:-:|:---|:---|:---|
| 1 | Full report (Báo cáo đầy đủ) | [../report/](../report/) | outline |
| 2 | Short report (Báo cáo tóm tắt, arXiv paper) | [ieee-vi/](ieee-vi/) and the other format folders | drafted |
| 3 | Slides (Slide trình bày) | [../slide/](../slide/) → `../presentations/3rd_report.pdf` | outline |
| 4 | Guides (Tài liệu hướng dẫn) | [../code/README.md](../code/README.md), [../code/docs/](../code/docs/) | exists |
| 5 | Source code + data | [../code/](../code/), Zenodo 10.5281/zenodo.24424157 | exists |
