# Full report (Báo cáo đầy đủ)

Deliverable 1 of section IV of the course guide ("Hướng dẫn làm và nộp tiểu luận IT5440, kỳ 2026.1"), written on the **HUST graduation thesis template (ENG VER)**.
The guide accepts Vietnamese or English; both are kept:

| Version | Folder | PDF |
|:---|:---|:---|
| Vietnamese (reference) | [`vi/`](vi/) | [`vi/main.pdf`](vi/main.pdf) |
| English (translation of `vi/`) | [`en/`](en/) | [`en/main.pdf`](en/main.pdf) |

Edit `vi/` first, then mirror the change in the same file of `en/`. Drafting notes print only with `\shownotestrue` in `preamble.tex`.

## Where to edit (inside `vi/` or `en/`)

| Part | File |
|:---|:---|
| Cover, topic, preface, pledge, abbreviations, abstract, duty roster | `frontmatter/*.tex` |
| Chapter N heading and order of its sections | `chapters/0N-name.tex` |
| Section N.K (one per file) | `chapters/0N-name/K-name.tex` |
| Appendix A–D | `appendix/*.tex` |
| Page layout, fonts, headings | `preamble.tex` |

Who did what is recorded in [`../CONTRIBUTIONS.md`](../CONTRIBUTIONS.md); a section may carry an `\owner{}` note, shown only with `\shownotestrue`.

## Layout (course guide III.1.2)

The template is used for the cover, front pages and styles; page layout and headings follow the course guide, set in `preamble.tex`:
A4, top 3.5 / bottom 3 / left 2.5 / right 2.5 cm, Times 13pt, 1.5 line spacing, 6pt between paragraphs, page number bottom centre;
chapter 16pt bold, section x.y 14pt bold UPPERCASE, subsection x.y.z 14pt bold, sub-subsection x.y.z.w 14pt italic.
Order: front matter, chapters, appendix, references (III.1.1).
References: IEEE style; more than 3 authors → first author + "và cộng sự" (`vi/IEEEtran-doi-vi.bst`) or "et al." (`en/`, the paper's .bst).

## Build

```bash
./build-pdf.sh report/vi report/en   # from the repository root (tectonic)
```
