# MTEval

A multi-scale benchmark and evaluation framework for metamorphic testing adequacy criteria.
Đề tài tiểu luận: đánh giá các tiêu chí đầy đủ (adequacy) của kiểm thử biến hình (metamorphic testing).

> This is the **course repository**. The official research artifact of the paper is [mteval-bench/mteval](https://github.com/mteval-bench/mteval) (release [v1.0](https://github.com/mteval-bench/mteval/releases/tag/v1.0)); the dataset is [10.5281/zenodo.24424157](https://doi.org/10.5281/zenodo.24424157).

## Group information

- **Group:** KMHMT-05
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

## Repository structure

| Folder | Contents (Nội dung) |
|:---|:---|
| [`references/`](references/) | **Reference** – PDFs of the papers the team collected, studied and used. |
| [`code/`](code/) | **Code** – Source code the team implemented (the `mteval` package, experiments, tests, docs). |
| [`paper/`](paper/) | **Paper** – The research paper: shared content in `paper/content/`, one folder per format and language in `paper/<type>/<language>/` (IEEE vi/en, ACM, Springer LNCS, Elsevier, arXiv). |
| [`report/`](report/) | **Report** – The full term-paper report required by the course guide (HUST thesis template): front matter, 7 chapters (one file per section), appendices. |
| [`slide/`](slide/) | **Slide** – Source of the final presentation required by the course guide (HUST_Beamer). |
| [`presentations/`](presentations/) | **Presentation** – Weekly presentation files delivered by the team. |
| [`evidence/`](evidence/README.md) | **Evidence** – Each main claim of the paper with its source data, script and verification status. |
| [`research/`](research/README.md) | **Research** – Plan for the follow-up research. |
| [`references/novelty_matrix.md`](references/novelty_matrix.md) | Matrix of novelty: what MTEval takes from prior work and what it adds. |
| [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) | **Contributions** – Team structure, each member's contributions and the project timeline. |
| [`AI_USAGE.md`](AI_USAGE.md) | **AI usage** – AI tools used, their scope, and how the team verified the results. |
| [`REVIEW_RESPONSE.md`](REVIEW_RESPONSE.md) | Response to each comment of the lecturer. |

```
mteval/
├── references/      # Reference: PDFs of papers (Author_Venue_Year)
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
├── slide/           # Slide: final presentation source (course guide)
│   └── sections/    #   NN-part.tex + NN-part/K-slide.tex
├── presentations/   # Presentation: weekly slides (PDF)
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
