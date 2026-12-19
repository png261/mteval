# MTEval — paper content (shared by every format)

The text, tables, figures and bibliography of the paper, written once and used by every format folder `../<type>/<language>/` (`ieee/vi`, `ieee/en`, `acm/en`, `lncs/en`, `elsevier/en`, `arxiv/en`).
Short paper (≈4 pages in IEEEtran), modelled on RCAEval (Pham et al., WWW'25 Companion, arXiv:2412.17015) and following `paper_outline.pdf`.

- `vi/` is the **source of truth**. After changing a number or a claim there, make the same change in the file with the same path in `en/` (see [en/README.md](en/README.md)).
- A format folder (`../<type>/<language>/`) only holds `main.tex` (class, fonts, title, authors); it reads `macros.tex`, `sections/00-abstract.tex` and `body.tex` from here.

## Layout

```
references.bib               # shared bibliography (both languages)
vi/ and en/, each with:
  macros.tex                 # drafting notes, notation, \tv... numbers
  body.tex                   # \input order of sections 01-08 (the abstract is placed by each format)
sections/
  00-abstract.tex
  01-introduction.tex        # wrapper: \section + \input of its parts
  01-introduction/           #   1-context, 2-limitations, 3-approach, 4-research-questions, 5-contributions
  02-background(.tex|/)      #   1-adequacy, 2-criteria, 3-benchmark-gaps
  03-benchmark(.tex|/)       #   0-overview, 1-subjects (thể loại × quy mô), 2-construction (quy trình 6 bước),
                             #   3-mrs-and-pairs, 4-trace-collection, 5-mutants-and-kills, 6-quality-and-format, 7-extensibility-license
  04-framework(.tex|/)       #   1-baselines, 2-sampling, 3-metrics
  05-evaluation(.tex|/)      #   0-setup, 1-rq1-effectiveness, 2-rq2-composition, 3-rq3-systems  (one subsection per RQ)
  06-discussion(.tex|/)      #   1-guidelines, 2-threats
  07-conclusion(.tex|/)      #   1-summary, 2-availability
tables/                      # table1-related, table2-subjects (quy mô + thể loại), table3-criteria, table4-rq1,
                             #   table5-tv2-delta, table8-tv2-moderators, tv2-numbers (TV2, sinh tự động)
figures/                     # fig1-overview (tổng quan + quy trình), fig3-rq2-trend; *.tex wrappers + *.pdf
```

Each `sections/NN-name.tex` only holds the `\section` heading, its `\label` and the `\input` lines. The text lives in the small files inside the matching folder: one subsection (or one paragraph group) per file.

## Thuật ngữ (glossary)

Dùng đúng một cách gọi cho mỗi khái niệm. Lần đầu xuất hiện trong bài: *tiếng Việt (English, viết tắt)*; sau đó chỉ dùng tên tiếng Việt hoặc viết tắt.

| Dùng | English | Không dùng |
|:---|:---|:---|
| kiểm thử biến hình (MT) | metamorphic testing | kiểm thử siêu hình |
| quan hệ biến hình (MR) | metamorphic relation | luật biến hình |
| input nguồn / input follow-up | source / follow-up input | đầu vào gốc, test con |
| cặp test $(t_a, t_b)$ | test pair | cặp kiểm thử, test case (cho cả cặp) |
| bên (bên nguồn, bên follow-up) | arm | nhánh (trùng với *branch*) |
| bộ test | test suite | tập test, bộ kiểm thử |
| tiêu chí độ đủ (tiêu chí) | adequacy criterion | thước đo, metric (cho khái niệm chung) |
| cách đo | metric (một cài đặt cụ thể, vd. `MC_line`) | tiêu chí (khi nói về cài đặt cụ thể) |
| độ phủ (dòng, nhánh, hàm) | coverage (line, branch, function) | độ bao phủ |
| số lần thực thi | hit count | tần số |
| mutant; bị kill | mutant; killed | đột biến (cho *mutant*), bị giết |
| kill matrix | kill matrix | ma trận giết |
| mutation score | mutation score | điểm đột biến |
| meta-metric | meta-metric | thước đo của thước đo |
| hệ thống | subject (system) | đối tượng, chương trình đích |
| gói (gói dữ liệu) | package | bộ (dễ nhầm với *bộ test*) |
| thể loại; tầng quy mô (Nhỏ/Trung bình/Lớn) | category; size tier | loại, cấp |
| đáp án | ground truth | sự thật nền |
| khả năng phát hiện lỗi | fault-detection effectiveness | hiệu quả bắt lỗi |

## Working together

- **One owner per file.** Edit only the files assigned to you; ask the owner before changing someone else's file.
- **One sentence per line** in `.tex` files. LaTeX ignores single line breaks, and Git diffs and merges become per-sentence instead of per-paragraph.
- **New subsection:** create a new file in the section's folder and add one `\input` line to the wrapper. Do not paste text into the wrapper.
- **References:** add new `references.bib` entries at the end of the file under a comment with your name, and check that the key does not exist yet. That avoids merge conflicts in the middle of the file.
- **Labels:** `sec:`, `tab:`, `fig:` + a short name. Search before adding one, since labels are global.
- **Format `main.tex` files, wrappers, `body.tex`, `macros.tex` and `references.bib` structure:** changed only by the lead.
- Work on a branch per person or per section, and merge through pull requests.

## Writing

- Each part has a `tomtat` block ("Nội dung cần trình bày") listing what to write. Replace it with prose as you go.
- `\TODO{...}` marks facts to check. Set `\shownotesfalse` in `vi/macros.tex` to hide all notes.
- Page budget (4 pages + references, notes hidden): abstract 150–200 words; §I 0.7; §II 0.7; §III ≤ 1.0; §IV + §V ≤ 1.0; §VI 0.3; §VII 0.2 — **all including tables and figures**. Check with `\shownotesfalse`: the PDF must stay at 4 pages before references.
- Numbers must come from `code/experiments/outputs/`; do not type results by hand.

## Build

Build a format, not this folder: see [`../README.md`](../README.md). `../../build-pdf.sh` builds every format locally with tectonic (there is no CI build for the PDFs); run it before opening a PR that touches `paper/`.
