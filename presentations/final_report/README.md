# Final presentation (Slide bảo vệ)

Deliverable 3 of section IV of the course guide, on the **HUST_Beamer** theme (same look as `../2nd_report.pdf`).
Final deck (updated on 23/12/2026 after the review of the third submission); the PDF is [`../final_report.pdf`](../final_report.pdf).

## Where to edit

| Part | File |
|:---|:---|
| Title slide and agenda | `sections/00-title.tex` |
| Part N (heading, slide order) | `sections/0N-name.tex` |
| One slide | `sections/0N-name/K-name.tex` |
| Shared canvas, text blocks, tables, plots | `components.tex` |
| References, thank-you | `sections/90-closing.tex` |
| Backup slides | `sections/99-backup.tex` |

## Build (XeLaTeX)

```bash
make pdf            # latexmk -xelatex
tectonic main.tex
```

`tectonic main.tex` builds it; copy `main.pdf` to `../final_report.pdf`. Set `\shownotesfalse` in `main.tex` to hide TODOs.
