# Final presentation (Slide bảo vệ)

Deliverable 3 of section IV of the course guide, on the **HUST_Beamer** theme (same look as `../2nd_report.pdf`).
Complete for submission round 3; the PDF is [`../final_report.pdf`](../final_report.pdf).

## Where to edit

| Part | File |
|:---|:---|
| Title slide and agenda | `sections/00-title.tex` |
| Part N (heading, slide order) | `sections/0N-name.tex` |
| One slide | `sections/0N-name/K-name.tex` |
| References, thank-you | `sections/90-closing.tex` |
| Backup slides | `sections/99-backup.tex` |

## Build (XeLaTeX)

```bash
make pdf            # latexmk -xelatex
tectonic main.tex
```

`./build-pdf.sh presentations/final_report` (repo root) builds it and copies the PDF to `../final_report.pdf`. Set `\shownotesfalse` in `main.tex` to hide TODOs.
