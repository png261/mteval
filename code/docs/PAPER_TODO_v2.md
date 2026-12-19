# Danh sách làm bài báo MTEval dễ hiểu (v2)

Ngày lập: 18/12/2026. Mục tiêu: người đọc hiểu được **nhóm làm gì** và **kết quả ra sao** mà không phải đọc hết bài. Phạm vi: `paper/content/` (sửa `vi/` trước, mirror sang `en/`, build lại cả 6 format). Không đổi kết quả hay số liệu. Bản trước: `PAPER_TODO_v1.md` (rút gọn câu chữ, đã làm phần lớn ngày 17/12, chưa commit); mục còn lại của v1 được chuyển vào đây.

## Trạng thái (18/12/2026)

Đã làm: mục 1 (khối "Kết quả chính" cuối Intro, `\rqanswer` lên đầu mỗi RQ, Conclusion có ý nghĩa cho người dùng MT), 4 (thang đọc τ_b bằng xác suất, giải thích Δτ, Holm, I², "không có ý nghĩa ≠ bằng nhau"), 5 (câu mở đầu mỗi tiểu mục III; digest Docker, số mutant bị loại, số mutant được chạy tới, chi tiết fork-server và `sql/` chuyển vào comment), 6 (câu kết luận trong caption của Bảng I–V, tab:checks, Hình rq2), 7 (bỏ "nhóm tự đặt", đường dẫn `code/experiments`; target `arxiv` trong `paper/ieee/vi/Makefile` bỏ mọi comment trước khi đóng gói, đã thử build), 9 (người đọc lạ tóm tắt đúng 3 ý; đã sửa 4 chỗ gây nhầm: mc_hit thuộc nhóm nào, chữ $k$ trong k-MR, "bảy cách đo" so với các hàng của Bảng IV, CI không chứa 0 nhưng không qua Holm).
Mục 8: `table9-tv2-delta-systems.tex` được báo cáo (`report/`) dùng nên giữ; ngân sách trang vẫn cần nhóm quyết; còn phải báo người phụ trách các tệp đã sửa.
Bỏ theo yêu cầu: mục 2, 3.

## Tóm tắt

- **Làm ngay, không đổi nội dung khoa học:** mục 1, 4, 6, 7.
- **Thay đổi làm bài dễ hiểu nhất:** mục 2 (một phân tích chính); cần nhóm quyết, liên quan `EXPERIMENT_TODO_v1.md` mục 2.
- **Tiêu chí hoàn thành:** mục 9 (người đọc lạ tóm tắt đúng trong 3 câu).

| # | Việc | Ưu tiên | Tệp chính | Cần nhóm quyết? |
|---|---|---|---|---|
| 1 | Nêu kết quả ngay từ đầu (Intro + mở đầu mỗi RQ) | P0 | `01-introduction/5-contributions.tex`, `05-evaluation/1..3-*.tex` | Không |
| 2 | Chọn một phân tích chính cho RQ1–RQ3 | P0 | `05-evaluation/*`, `tables/table5-tv2-delta.tex`, `table8-tv2-moderators.tex` | **Có** |
| 3 | Kể chuyện bằng 3 cách đo đại diện | P1 | `05-evaluation/*`, `06-discussion/1-guidelines.tex` | Không |
| 4 | Giải thích con số và thống kê bằng lời | P0 | `04-framework/3-metrics.tex`, `05-evaluation/*` | Không |
| 5 | Mục III: "dữ liệu có gì, vì sao tin được" | P1 | `03-benchmark/*` | Có (appendix hay không) |
| 6 | Caption có câu kết luận | P0 | `tables/*`, `figures/*` | Không |
| 7 | Bỏ dấu vết nội bộ khỏi văn bản | P0 | toàn bài | Không |
| 8 | Việc còn lại từ v1 | P2 | xem mục | Một phần |
| 9 | Kiểm tra với người đọc lạ | P0 | – | Không |

---

## 1. Nêu kết quả ngay từ đầu (P0)

- [ ] Cuối Introduction (sau Contributions) thêm khối **"Kết quả chính"**: 3 gạch đầu dòng, mỗi RQ một câu, có con số chính (ví dụ RQ1: MC và mc\_hit đứng đầu, τ_b 0,15–0,16 so với 0,07, nhưng không qua Holm).
- [ ] Mỗi mục RQ1–RQ3 mở đầu bằng **một câu trả lời**, sau đó mới là bằng chứng. Cân nhắc chuyển `\rqanswer` lên đầu mục, hoặc giữ ở cuối nhưng thêm câu chủ đề ở đầu.
- [ ] Conclusion không lặp lại nguyên văn: tóm tắt + ý nghĩa cho người dùng MT.

## 2. Chọn một phân tích chính (P0, cần nhóm quyết)

Hiện có hai phân tích (Bảng IV và Bảng V) với estimator khác nhau và cách chia MR khác nhau (chia đều và Dirichlet), cho MC$_{line}$ lần lượt +0,08 và +0,17. Người đọc không biết nên tin con số nào.

- [ ] Nhóm chọn phân tích chính (ghi lý do vào `code/docs/PROTOCOL.md`).
- [ ] Văn bản RQ1–RQ3 chỉ dùng số của phân tích chính.
- [ ] Phân tích kia: một câu "kiểm tra chéo cho cùng kết luận" + bảng chuyển sang appendix hoặc artifact.
- [ ] RQ3 hiện dựa hoàn toàn trên phân tích kiểm tra chéo (moderator, Mantel–Haenszel): nếu chọn Bảng IV làm chính thì phải ghi rõ RQ3 dùng phân tích nào và vì sao.

## 3. Kể chuyện bằng 3 cách đo đại diện (P1)

Văn bản hiện có khoảng 20 tên cách đo (6 khoảng cách của Cao, TD$_{lev/lex/tfidf}$, k-MR với k = 1 và 2, MTcoverage, TSDm, …).

- [ ] Văn bản dùng 3 cách đo đại diện: \covline (mốc), MC$_{line}$ (vi sai) và mc\_hit (tần suất).
- [ ] Các cách đo khác chỉ nói theo nhóm ("nhóm khoảng cách ngang \covline", "nhóm đa dạng input gần 0"); số chi tiết để trong Bảng IV.
- [ ] Mỗi đoạn chỉ giữ con số cần cho kết luận của đoạn đó.

## 4. Giải thích con số bằng lời (P0)

- [ ] IV-C: thêm một câu thang đọc τ_b (ví dụ < 0,2 yếu) kèm trích dẫn có trong `references.bib` (chưa có thì ghi `\TODO{}`).
- [ ] Lần đầu dùng mỗi khái niệm thì kèm một mệnh đề nói nó trả lời câu hỏi gì: Δτ, Holm, partial Kendall ("X có thêm thông tin ngoài độ phủ dòng không"), I² ("kết quả khác nhau thật giữa các hệ thống"), MDE/lực.
- [ ] Mỗi khi kết quả "không có ý nghĩa", nói rõ đó là "chưa đủ bằng chứng" chứ không phải "bằng nhau".

## 5. Mục III: dữ liệu có gì, vì sao tin được (P1)

- [ ] Mỗi tiểu mục mở đầu bằng **một câu nói nó cho người đọc biết điều gì**.
- [ ] Giữ: Hình pipeline, Bảng hệ thống, Bảng kiểm chứng (`tab:checks`), cảnh báo crash/reached (vì ảnh hưởng kết quả).
- [ ] Chuyển sang appendix/datasheet: số mutant bị loại (33/19.361, 35/14.363), fork-server và 18.180 ô, chi tiết SAE, phiên bản check-in, digest Docker, phân bố cặp bị loại.
- [ ] Nhóm quyết: bài có appendix hay chỉ dẫn sang datasheet.

## 6. Caption có câu kết luận (P0)

- [ ] Mỗi caption thêm **một câu nêu điều người đọc nên thấy** (ví dụ Hình pooled: "MC và mc\_hit đứng đầu nhưng CI chồng lên \covline").
- [ ] Kiểm tra: chỉ đọc abstract + hình + bảng vẫn hiểu được kết quả chính.
- [ ] Danh sách: Bảng I–V, tab:checks, Hình pipeline, overview, example, protocol, pooled, rq2-trend.

## 7. Bỏ dấu vết nội bộ (P0)

- [ ] Văn bản: bỏ các cụm "do nhóm tự đặt", "Nhóm 2", "TV2"; đổi thành "do chúng tôi định nghĩa" hoặc bỏ.
- [ ] Đường dẫn `code/experiments/full_v1`, `tv2_v5` trong Mục V-0: thay bằng một câu chỉ tới artifact (README).
- [ ] Tên macro/bảng `tv2-*` không lộ ra PDF.
- [ ] Ghi chú dạng log trong comment (ngày, server, tên người): không lộ ra PDF; dọn trước khi nộp arXiv (arXiv công bố cả mã nguồn .tex).

## 8. Việc còn lại từ v1 (P2)

- [ ] `en/tables/table9-tv2-delta-systems.tex` chỉ có ở `en/`: dùng hay xoá.
- [ ] Ngân sách trang: `content/README.md` ghi 4 trang, bài hiện 11 (vi) / 12 (en). Nhóm quyết venue và giới hạn trang thật; cập nhật README.
- [ ] Commit các thay đổi của v1 (chưa commit) và báo người phụ trách các tệp đã sửa (quy tắc "one owner per file").

## 10. Mạch truyện xuyên suốt (P0) — đã làm 18/12

Mạch: trực giác "hai bên chạy giống nhau thì MR không kiểm gì, nên cách đo vi sai phải tốt hơn độ phủ" → vì sao chưa kiểm được (thiếu dữ liệu (a)–(c)) → RQ1 kiểm trực giác → hai câu hỏi dẫn sang RQ2 (khoảng cách với bài gốc) và RQ3 (khác biệt giữa hệ thống) → RQ3 kiểm trực tiếp cơ chế → khép lại ở Discussion/Conclusion.

- [x] Intro đoạn 1: nêu trực giác làm câu hỏi trung tâm.
- [x] Mục III: mỗi bước mở đầu bằng điều kiện (a), (b), (c) mà nó đáp ứng.
- [x] Cuối RQ1: đoạn chuyển nêu hai câu hỏi dẫn sang RQ2, RQ3.
- [x] RQ2: nối với kết luận gốc ở Bảng II, viết là giả thuyết chưa kiểm chứng.
- [x] RQ3: Mantel–Haenszel trình bày là phép kiểm trực giác ban đầu, rồi mới đến đặc trưng hệ thống.
- [x] Discussion: mỗi khuyến nghị có "vì RQx…"; Conclusion kể lại mạch truyện.
- [x] Kiểm tra lại bằng người đọc lạ: hiểu đúng câu hỏi chính, kết thúc và lý do có RQ2/RQ3; đã sửa các chỗ nhảy (lý do RQ2/RQ3 trong Intro, chú thích quy tắc RQ2/RQ3, báo trước phân tích kiểm tra chéo và MTcoverage ở V-0, mục đích của mutant dư thừa).
- [ ] Còn lại: IV-A Baseline đứng trước giao thức lấy mẫu (đổi thứ tự tiểu mục cần sửa wrapper `04-framework.tex`).

## 9. Kiểm tra với người đọc lạ (P0, tiêu chí hoàn thành)

- [ ] Một người ngoài nhóm (hoặc một agent không có ngữ cảnh) đọc 10 phút: Abstract, Intro, hình, bảng, câu trả lời RQ.
- [ ] Họ viết lại 3 câu: nhóm làm gì, so sánh thế nào, kết quả ra sao.
- [ ] Đạt khi cả 3 câu đúng; nếu sai chỗ nào thì sửa chỗ đó rồi kiểm tra lại.
- [ ] Build cả 6 format, không có `??`.
