# Full report (Báo cáo đầy đủ), outline

Deliverable 1 of section IV of the course guide ("Hướng dẫn làm và nộp tiểu luận IT5440, kỳ 2026.1"), written on the **HUST graduation thesis template (ENG VER)**.
Outline only: every part has a gray "[To be written]" box and a red `\TODO{}`.

## Where to edit

| Part | File |
|:---|:---|
| Cover, topic, preface, pledge, abbreviations, abstract, duty roster | `frontmatter/*.tex` |
| Chapter N heading and order of its sections | `chapters/0N-name.tex` |
| Section N.K (one per file) | `chapters/0N-name/K-name.tex` |
| Appendix A–D | `appendix/*.tex` |
| Page layout, fonts, headings | `preamble.tex` |

Each section file starts with `\owner{\TODO{name}}`, so the work can be split between members.

## Layout (course guide III.1.2)

The template is used for the cover, front pages and styles; page layout and headings follow the course guide, set in `preamble.tex`:
A4, top 3.5 / bottom 3 / left 2.5 / right 2.5 cm, Times 13pt, 1.5 line spacing, 6pt between paragraphs, page number bottom centre;
chapter 16pt bold, section x.y 14pt bold UPPERCASE, subsection x.y.z 14pt bold, sub-subsection x.y.z.w 14pt italic.
References: IEEE style; more than 3 authors → first author + "et al." (`bstctl.bib`).

## Build

```bash
make pdf            # latexmk + pdfLaTeX + BibTeX (as CI)
tectonic main.tex   # without TeX Live
```

Set `\shownotesfalse` in `preamble.tex` to hide the outline boxes and TODOs.
