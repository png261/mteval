# Final presentation (Slide bảo vệ), outline

Deliverable 3 of section IV of the course guide, on the **HUST_Beamer** theme (same look as `presentations/2nd_report.pdf`).
Outline only: every slide has bullets, a "Ý chính" line and a red `\TODO{}`.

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

When done, export to `presentations/3rd_report.pdf` and add a line to that folder's README. Set `\shownotesfalse` in `main.tex` to hide TODOs.
