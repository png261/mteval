# Phần của TV2 (A. Quang Anh) trong bài arXiv

Phần này gồm các cách đo vi sai (MC và biến thể, C\_pair, C\_sub, C\_diff\_entropy), họ khoảng cách thực thi (Cao et al., ED\_*), các meta-metric decision / diagnostic / dispersion, và kết quả RQ1--RQ3 của TV2 trên 11 gói. Xem trước riêng: `tectonic -X compile tv2-preview.tex` (hoặc `pdflatex` + `bibtex`). Bản đầy đủ khoảng 2,4 trang IEEEtran hai cột kể cả 3 bảng và 1 hình; bản rút gọn ~0,3 trang.

## Các file (mỗi file một người phụ trách: TV2)
| File | Chèn vào | Ghi chú |
|:---|:---|:---|
| `sections/04-framework/4-tv2-measures.tex` | `04-framework.tex` | Định nghĩa các cách đo; có `\TODO` chưa đối chiếu Cao 2013 |
| `sections/04-framework/5-tv2-inference.tex` | `04-framework.tex` | Giao thức, $\Delta\tau$ + CI + Holm, hồi quy, Mantel--Haenszel |
| `sections/05-evaluation/4-tv2-delta.tex` | `05-evaluation.tex` | Kết quả RQ1 so với cov\_line; kèm `tables/table5-tv2-delta.tex`, `figures/fig4-tv2-forest.tex` |
| `sections/05-evaluation/5-tv2-mechanism.tex` | `05-evaluation.tex` | RQ2 (thiết kế, tầng quy mô) và RQ3 (OR, hồi quy meta theo đặc trưng hệ thống); kèm `tables/table6-tv2-mh.tex`, `tables/table8-tv2-moderators.tex` |
| (bản rút gọn, trước đây `6-tv2-summary.tex`) | `05-evaluation/1-rq1-effectiveness.tex`, `2-rq2-composition.tex`, `3-rq3-systems.tex` | Bài chính dùng bản rút gọn, nay chia theo RQ: kiểm tra chéo và Bảng V ở RQ1, Cross-MR ở RQ2, tầng quy mô và Mantel--Haenszel ở RQ3 |
| `sections/06-discussion/3-tv2-meta-audit.tex` | `06-discussion.tex` | Kiểm tra meta-metric; kèm `tables/table7-tv2-meta.tex` |
| `sections/06-discussion/4-tv2-threats.tex` | `06-discussion.tex` | Có thể gộp vào `2-threats.tex` |

Thêm một lần `\input{tables/tv2-numbers}` (sau `\begin{document}` hoặc trong phần tiền đề của `main.tex`). Tham chiếu chéo cần có: `sec:sampling` (Nhóm 2). Thư viện: không cần gói mới (dùng `amsmath`, `booktabs`, `graphicx` đã có trong `main.tex`). Nhãn mới: `sec:tv2-*`, `tab:tv2-*`, `fig:tv2-forest`, `eq:mc`. Trích dẫn mới (cuối `references.bib`): `dersimonian1986meta`, `inthout2014hksj`, `mantel1959statistical` (có `TODO` kiểm tra trang/DOI).

## Số liệu
Mọi con số trong văn bản là macro `\tv...` trong `tables/tv2-numbers.tex`; ba bảng và hình sinh bằng
```
cd code && python experiments/make_tv2_paper_assets.py --inp experiments/outputs/tv2_eval_v5 --paper ../paper/draft/arxiv-short
```
từ kết quả của `run_tv2_meta_eval.py`, `analyze_tv2_meta_eval.py`, `analyze_tv2_rq1_rq2.py`, `analyze_tv2_rq3_mh.py`, `analyze_tv2_followup.py` (lực/MDE, so sánh Bảng IV–V, hồi quy meta RQ3). Script cũng ghi `table5-tv2-delta.tex`, `table8-tv2-moderators.tex` và `tv2-numbers.tex` của bản tiếng Anh (`--paper-en`). Không sửa tay các file sinh tự động; chạy lại script khi có dữ liệu mới.

## Thay đổi theo nhận xét lần 2 của giảng viên (13/12/2026)
- Bảng V chỉ còn 9 cách đo đã công bố (Ba et al., Cao et al.); tám cách đo tự đặt vẫn trong họ Holm 17 nhưng không báo cáo.
- Thêm cột MDE (lực 80\%, bước Holm đầu tiên) và kiểm tra độ nhạy khi nhân SE bootstrap.
- Giải thích chênh lệch Bảng IV (+0,08) và Bảng V (+0,17): tcas, tỷ lệ Dirichlet, cách ước lượng.
- RQ3: hồi quy meta theo 6 đặc trưng hệ thống (Bảng VIII); không đặc trưng nào giải thích được.

## Cần lưu ý khi ghép
- (Đã xử lý) Bảng hệ thống của Nhóm 1 đã dùng gói SQLite toàn quần thể (19.328 mutant).
- Phần TV2 dùng 11 gói (không CVC4, vì không mutant nào bị kill).
- Cao et al. (QSIC 2013): công thức đã đối chiếu với bản accepted manuscript (doi 10.25916/sut.26215733), khớp code (10/12).
