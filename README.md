# MTEval

A multi-scale benchmark and evaluation framework for metamorphic testing adequacy criteria.
Đề tài tiểu luận: đánh giá các tiêu chí đầy đủ (adequacy) của kiểm thử biến hình (metamorphic testing).

> This is the **course repository**. The official research artifact of the paper is [mteval-bench/mteval](https://github.com/mteval-bench/mteval) (release [v1.0](https://github.com/mteval-bench/mteval/releases/tag/v1.0)); the dataset is [10.5281/zenodo.24424157](https://doi.org/10.5281/zenodo.24424157).

## Group information

- **Group:** KHMT-05
- **Topic:** KH-01
- **Leader:** Nguyễn Hữu Phương

| No. | Student ID | Full name | Role |
|:--:|:---|:---|:---|
| 1 | 20252582M | Nguyễn Đức Huy | Member |
| 2 | 20262095M | Vũ Thị Hạnh Trang | Member |
| 3 | 20262087M | Dương Minh Đức | Member |
| 4 | 20262224M | Nguyễn Hữu Phương | **Leader** |
| 5 | 20262089M | Nguyễn Khánh Chi | Member |
| 6 | 20262096M | Nguyễn Nho Quốc Việt | Member |
| 7 | 20262437M | Nguyễn Đình Quang Anh | Member |

## Main results

MTEval is a benchmark of 11 C/C++ systems: 52,092 test pairs (49,604 valid) labeled by their metamorphic relation, with the coverage of each side and kill matrices over 44,403 mutants. Every measure is compared with branch coverage on the same ground truth (mutation score) and the same test suite size.

- **RQ1 (effectiveness).** At equal test suite size every measure correlates weakly with the mutation score: the mean τ_b of branch coverage at k = 100 is only 0.09 [0.05; 0.14]. None of five published MT adequacy measures is reliably better than branch coverage. Metamorphic Coverage (MC) is inconclusive: mean gain in Kendall τ_b +0.05, 95% CI [-0.08; +0.17]. Test Set Diameter tends to be worse.
- **RQ2 (protocol).** The protocol changes the correlations more than the choice of measure: without fixing size, branch coverage reaches τ_b = 0.51, but only 0.13 once size is partialled out (partial Kendall τ_b; 0.12 when computed at fixed size). Pooling MR combinations raises MC by +0.16 and BCMD by +0.26 (only the CI of BCMD excludes 0, and it is unadjusted: after Holm over the 19 changes of RQ2, p = 0.32, so the pooling result is exploratory).
- **RQ3 (across systems).** The gain of a measure varies widely across systems; the share of pairs whose two sides execute identically does not predict it (exploratory).

Each claim, with its data, script and verification status: [`evidence/README.md`](evidence/README.md).

## Deliverables (direct links)

| Deliverable | PDF | Source |
|:---|:---|:---|
| Paper (English, IEEE) | [`paper/ieee/en/main.pdf`](paper/ieee/en/main.pdf) | [`paper/content/en/`](paper/content/en/), [`paper/ieee/en/main.tex`](paper/ieee/en/main.tex) |
| Paper (English, arXiv preprint) | [`paper/arxiv/en/main.pdf`](paper/arxiv/en/main.pdf) | [`paper/arxiv/en/main.tex`](paper/arxiv/en/main.tex) |
| Paper (Vietnamese, IEEE) | [`paper/ieee/vi/main.pdf`](paper/ieee/vi/main.pdf) | [`paper/content/vi/`](paper/content/vi/) |
| Report (term paper), Vietnamese | [`report/vi/main.pdf`](report/vi/main.pdf) | [`report/vi/`](report/vi/) |
| Report (term paper), English | [`report/en/main.pdf`](report/en/main.pdf) | [`report/en/`](report/en/) |
| Slides (final) | [`presentations/final_report.pdf`](presentations/final_report.pdf) | [`presentations/final_report/`](presentations/final_report/) |
| Tool `mteval` | — | [`code/`](code/README.md): [INSTALL](code/INSTALL.md), [REPRODUCE](code/REPRODUCE.md) |
| Evidence | — | [`evidence/README.md`](evidence/README.md) |
| Research blueprint | — | [`research/README.md`](research/README.md) |
| Response to reviews | — | [`REVIEW_RESPONSE.md`](REVIEW_RESPONSE.md) |

All PDFs are built with `tectonic main.tex` in the folder of each `main.tex`.

## Repository structure

| Folder | Contents (Nội dung) |
|:---|:---|
| [`references/`](references/) | **Reference** – the papers the team collected, studied and used, listed by DOI (no PDFs of other authors' papers). |
| [`code/`](code/) | **Code** – Source code the team implemented (the `mteval` package, experiments, tests, docs). |
| [`paper/`](paper/) | **Paper** – The research paper: shared content in `paper/content/`, one folder per format and language in `paper/<type>/<language>/` (IEEE vi/en, ACM, Springer LNCS, Elsevier, arXiv). |
| [`report/`](report/) | **Report** – The full term-paper report required by the course guide (HUST thesis template): front matter, 7 chapters (one file per section), appendices. |
| [`presentations/`](presentations/) | **Presentation** – Progress decks (`1st_report.pdf`, `2nd_report.pdf`) and the final deck: [`final_report.pdf`](presentations/final_report.pdf), source in [`final_report/`](presentations/final_report/) (HUST_Beamer). |
| [`evidence/`](evidence/README.md) | **Evidence** – Each main claim of the paper with its source data, script and verification status. |
| [`research/`](research/README.md) | **Research** – Plan for the follow-up research. |
| [`references/novelty_matrix.md`](references/novelty_matrix.md) | Matrix of novelty: what MTEval takes from prior work and what it adds. |
| [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) | **Contributions** – Team structure, each member's contributions and the project timeline. |
| [`AI_USAGE.md`](AI_USAGE.md) | **AI usage** – AI tools used, their scope, and how the team verified the results. |
| [`REVIEW_RESPONSE.md`](REVIEW_RESPONSE.md) | Response to each comment of the lecturer. |

```
mteval/
├── references/      # Reference: papers used (by DOI), search log, novelty matrix
├── code/            # Code: mteval package, experiments, tests, docs
├── paper/           # Paper
│   ├── content/     #   shared text, tables, figures, references (vi = source of truth, en)
│   ├── ieee/        #   IEEEtran: vi/, en/
│   ├── acm/         #   ACM acmart: en/
│   ├── lncs/        #   Springer LNCS: en/
│   ├── elsevier/    #   Elsevier elsarticle: en/
│   └── arxiv/       #   arXiv one-column preprint: en/
├── report/          # Report: full term-paper report (course guide)
│   ├── frontmatter/ #   cover, topic, pledge, abbreviations, abstract, duty roster
│   ├── chapters/    #   NN-name.tex + NN-name/K-section.tex
│   └── appendix/    #   one appendix per file
│   └── sections/    #   NN-part.tex + NN-part/K-slide.tex
├── presentations/   # Presentation: progress decks (PDF) and the final deck
│   └── final_report/ #   source of final_report.pdf: sections/NN-part.tex + NN-part/K-slide.tex
├── LICENSE  CONTRIBUTING.md  CONTRIBUTIONS.md  AI_USAGE.md  CHANGELOG.md
└── AGENTS.md  CLAUDE.md   # AI-agent guidance (each folder has its own)
```

## Quick start

```bash
cd code
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

See [`code/README.md`](code/README.md) for the full framework documentation, benchmark, and CLI usage.
