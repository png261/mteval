# MTEval

A multi-scale benchmark and evaluation framework for metamorphic testing adequacy criteria.
Đề tài tiểu luận: đánh giá các tiêu chí đầy đủ (adequacy) của kiểm thử biến hình (metamorphic testing).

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
| [`paper/`](paper/) | **Paper** – The term-paper report and the material needed to grow it into a full paper. |
| [`presentations/`](presentations/) | **Presentation** – Weekly presentation files delivered by the team. |

```
mteval/
├── references/      # Reference: PDFs of papers (Author_Venue_Year)
├── code/            # Code: mteval package, experiments, tests, docs
├── paper/           # Paper: report and paper drafts
├── presentations/   # Presentation: weekly slides (PDF)
├── LICENSE  CONTRIBUTING.md  CHANGELOG.md
└── AGENTS.md  CLAUDE.md   # AI-agent guidance (each folder has its own)
```

## Git hooks (secret scanning)

A native `pre-commit` hook in [`.githooks/`](.githooks/) runs [gitleaks](https://github.com/gitleaks/gitleaks) on staged changes and blocks the commit if a secret is found. Enable it once per clone:

```bash
brew install gitleaks            # or see the gitleaks install docs
git config core.hooksPath .githooks
```

Config lives in [`.gitleaks.toml`](.gitleaks.toml). Never commit tokens such as `ZENODO_TOKEN`; keep them in the environment.

## Quick start

```bash
cd code
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

See [`code/README.md`](code/README.md) for the full framework documentation, benchmark, and CLI usage.
