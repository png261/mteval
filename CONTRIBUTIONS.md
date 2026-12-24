# Đóng góp của các thành viên

Nhóm KHMT-05 · Đề tài KH-01 (MTEval) · Giảng viên hướng dẫn: Huỳnh Quyết Thắng

## Cơ cấu nhóm

Nhóm gồm 7 thành viên, do nhóm trưởng điều phối chung và chia thành hai nhóm nhỏ. Nhóm họp hai buổi mỗi tuần: thứ Năm và tối Chủ nhật.

| Nhóm | Trưởng nhóm | Thành viên | Phụ trách |
|:---|:---|:---|:---|
| Cả nhóm | Nguyễn Hữu Phương | 7 thành viên | Định hướng, framework, khung và review bài báo |
| Nhóm nhỏ 1 | Nguyễn Khánh Chi | Vũ Thị Hạnh Trang, Nguyễn Nho Quốc Việt | Xây dựng và kiểm chứng bộ dữ liệu MTEval |
| Nhóm nhỏ 2 | Dương Minh Đức | Nguyễn Đình Quang Anh, Nguyễn Đức Huy | Cách đo, meta-metric và ba câu hỏi nghiên cứu (RQ1–RQ3) |

- **Nhóm nhỏ 1** tạo ra bộ dữ liệu: chọn hệ thống và MR, sinh cặp test, chạy mutant, lập kill matrix, đóng gói 11 gói lên Zenodo và kiểm chứng chúng tái lập được.
- **Nhóm nhỏ 2** trả lời ba RQ: chia cách đo và meta-metric cho ba người (TV1–TV3), chạy trên các hệ thống, gộp kết quả và kiểm tra chéo kết luận.

## Tóm tắt đóng góp

| Thành viên | Vai trò trong nhóm | Vai trò (CRediT) | Đóng góp chính |
|:---|:---|:---|:---|
| Nguyễn Hữu Phương | Nhóm trưởng | Định hướng nghiên cứu, phương pháp, phần mềm, viết bản thảo, review và chỉnh sửa, điều phối | Hướng nghiên cứu và thiết kế phân tích; framework `mteval` dùng chung; khung, lập luận và bản cuối của bài báo |
| Nguyễn Khánh Chi | Trưởng nhóm nhỏ 1 | Xây dựng dữ liệu, thực nghiệm, phần mềm, phân tích, kiểm chứng, viết bản thảo, điều phối nhóm nhỏ 1 | Bộ dữ liệu MTEval gồm 11 hệ thống, công khai trên Zenodo |
| Vũ Thị Hạnh Trang | Thành viên nhóm nhỏ 1 | Phân tích, kiểm chứng, trực quan hoá, viết bản thảo | Kiểm tra độ bền của kết luận theo sáu cách chọn mutant: với mutant tối thiểu, nhãn của MC và TSDm đổi, các kết luận khác giữ nguyên |
| Nguyễn Nho Quốc Việt | Thành viên nhóm nhỏ 1 | Kiểm chứng, thực nghiệm, xây dựng dữ liệu | Bằng chứng rằng bộ dữ liệu tái lập được độc lập |
| Dương Minh Đức | Trưởng nhóm nhỏ 2 | Phương pháp, phần mềm, phân tích, trực quan hoá, viết bản thảo, điều phối nhóm nhỏ 2 | Pipeline phân tích chính và kết quả đầu tiên cho RQ1–RQ3 |
| Nguyễn Đình Quang Anh | Thành viên nhóm nhỏ 2 | Kiểm chứng, phân tích, phần mềm, viết bản thảo | Phân tích kiểm tra chéo độc lập các kết luận |
| Nguyễn Đức Huy | Thành viên nhóm nhỏ 2 | Phần mềm, phân tích, thực nghiệm | Module phân tích gộp và đánh giá meta-metric trên dữ liệu thật |

## Chi tiết từng thành viên

**Nguyễn Hữu Phương** — nhóm trưởng
- *Kết quả:* đề tài có hướng đi rõ ràng và một bài báo thống nhất từ phần việc của bảy người.
- Tổ chức họp, chia việc cho hai nhóm nhỏ, theo dõi tiến độ; review và gộp mọi thay đổi ([danh sách PR đã gộp](https://github.com/png261/mteval/pulls?q=is%3Apr+is%3Amerged)).
- Đề xuất chuyển từ kiểm chứng Metamorphic Coverage sang benchmark MTEval; chốt ba RQ ([PR #30](https://github.com/png261/mteval/pull/30)).
- Xây framework `mteval`: registry cách đo và meta-metric, bộ nạp và kiểm tra dữ liệu, CLI, test, CI ([PR #1](https://github.com/png261/mteval/pull/1), [PR #2](https://github.com/png261/mteval/pull/2), [PR #3](https://github.com/png261/mteval/pull/3), [PR #5](https://github.com/png261/mteval/pull/5), [PR #10](https://github.com/png261/mteval/pull/10); thư mục [`code/mteval/`](https://github.com/png261/mteval/tree/main/code/mteval) và [`code/tests/`](https://github.com/png261/mteval/tree/main/code/tests)).
- Tạo khung bài báo (tiếng Việt và tiếng Anh, sáu định dạng), báo cáo và slide ([PR #12](https://github.com/png261/mteval/pull/12), [PR #40](https://github.com/png261/mteval/pull/40), [PR #41](https://github.com/png261/mteval/pull/41), [PR #72](https://github.com/png261/mteval/pull/72)).
- Thiết kế phân tích của bản v3 (hệ thống là đơn vị, baseline độ phủ nhánh, quy tắc kết luận); viết lại Mục IV–V cho bản v3; viết phần giới thiệu, tổng quan, thảo luận và kết luận ([PR #50](https://github.com/png261/mteval/pull/50), [PR #51](https://github.com/png261/mteval/pull/51), [PR #52](https://github.com/png261/mteval/pull/52)).
- Lập hồ sơ kiểm chứng, giải trình tiếp thu nhận xét và sửa theo góp ý sau lần nộp thứ ba: phạm vi kết luận về k-MR, khuyến nghị về độ phủ nhánh, trả lời Chen và cộng sự, điểm từng bộ test trong kho ([PR #64](https://github.com/png261/mteval/pull/64), [PR #67](https://github.com/png261/mteval/pull/67), [PR #85](https://github.com/png261/mteval/pull/85)).
- *Dùng AI:* dùng Claude Code để viết mã, soạn và dịch văn bản, định dạng LaTeX; các commit này có dòng `Co-Authored-By: Claude`. Số liệu sinh từ script trong `code/experiments/` và được kiểm lại trước khi đưa vào bài.

**Nguyễn Khánh Chi** — trưởng nhóm nhỏ 1
- *Kết quả:* bộ dữ liệu MTEval, nền tảng của mọi kết quả trong bài báo.
- Điều phối nhóm nhỏ 1; viết và hoàn thiện Mục III (benchmark) và Bảng III.
- Rà soát và loại dữ liệu không đo thật; chốt schema gói dữ liệu v1; xây quy trình phát hành, đưa 11 gói lên Zenodo và giữ catalog, datasheet, changelog khớp với các gói.
- Chạy toàn bộ mutant của SQLite, DuckDB, Z3 và grep, chạy lỗi cài sẵn của SIR; chạy lại các ô crash để kiểm tra độ ổn định.
- Sửa tập mutant bị kill của Z3 và tính lại số liên quan; lọc mutant tương đương trên 11 hệ thống.
- Tính lại kiểm định từng hệ thống cho RQ1 (bootstrap 10.000 lần, hiệu chỉnh Holm); kiểm tra độ bền bằng cách bỏ từng hệ thống và dùng lỗi cài sẵn; kiểm tra cách gộp cho RQ2.
- *Dùng AI:* dùng Claude Code hỗ trợ viết mã, chạy kiểm tra và soạn văn bản. Số liệu sinh từ script và được kiểm lại trước khi đưa vào bài.
- *Bằng chứng:* [PR #16](https://github.com/png261/mteval/pull/16) (toàn bộ mutant của SQLite, bỏ CVC4), [PR #42](https://github.com/png261/mteval/pull/42) và [PR #43](https://github.com/png261/mteval/pull/43) (rà soát dữ liệu và catalog), [PR #62](https://github.com/png261/mteval/pull/62) (lỗi cài sẵn cho RQ1), commit [`b56eca5`](https://github.com/png261/mteval/commit/b56eca5) (kiểm định từng hệ thống, gộp MR, mutant tương đương, sửa Z3), [PR #89](https://github.com/png261/mteval/pull/89) (sửa lỗi đọc điểm để tính lại được 9/36), bộ dữ liệu trên Zenodo ([10.5281/zenodo.24424157](https://doi.org/10.5281/zenodo.24424157)).

**Vũ Thị Hạnh Trang** — thành viên nhóm nhỏ 1
- *Kết quả:* với mutant tối thiểu, MC đổi sang không tốt hơn, TSDm đổi sang kém hơn; các kết luận khác giữ nguyên.
- Chạy gói SIR print_tokens (158/158 mutant); print_tokens2 dừng giữa chừng vì gcov báo số đếm âm (lỗi GCC 68080).
- Tính lại số liệu của 10 gói v1 (360/360 dòng khớp); chấm lại các cách đo theo sáu cách chọn mutant khác nhau (chỉ mutant kill được, mutant subsuming, bỏ toán tử Mull chiếm đa số, cân bằng toán tử, kill không do crash, lỗi cài sẵn của SIR) trên 10 bộ test công bố và 200 bộ lấy mẫu lại.
- Kiểm chứng lại trên 11 gói tải từ Zenodo (10 gói trùng khớp hoàn toàn) bằng một script tính độc lập; phân tích độ lệch của tập mutant và mutant dư thừa.
- Sửa kill matrix chặt để loại cả ô timeout.
- Viết bản nháp Mục III (sinh mutant và kill matrix), bảng các hệ thống và Hình 1; script số liệu Mục III.
- *Dùng AI:* lịch sử git không ghi công cụ AI ở commit nào của Trang (26 commit, không có dòng `Co-Authored-By` của công cụ AI). Dòng này do nhóm trưởng ghi theo lịch sử git ngày 24/12/2026; Trang chưa tự khai phần dùng AI.
- *Bằng chứng:* [nhánh `Trang.VTH262095M-sir-printtokens-results`](https://github.com/png261/mteval/tree/Trang.VTH262095M-sir-printtokens-results/runs), thư mục `runs/2026-11-27_sir_printtokens` và `runs/2026-12-03_robustness_mutant_bias`; [PR #15](https://github.com/png261/mteval/pull/15) (Mục III, bảng các hệ thống, Hình 1 và script số liệu); commit [`b50a514`](https://github.com/png261/mteval/commit/b50a514) (kill matrix chặt loại ô timeout).

**Nguyễn Nho Quốc Việt** — thành viên nhóm nhỏ 1
- *Kết quả:* năm chương trình SIR được dựng lại từ mã nguồn, 97,75–100% ô kill trùng với gói trên Zenodo.
- Dựng lại tcas, tot_info, replace, schedule và schedule2 từ mã nguồn rồi đối chiếu từng ô kill với gói trên Zenodo; đây là năm chương trình mà bài báo nêu. Riêng schedule2 phải sửa tỉ lệ sinh cặp test trong `sir_gen.py` từ 0,999 thành 1,00 mới khớp ([`6a6833d`](https://github.com/png261/mteval/commit/6a6833d), [`7dea829`](https://github.com/png261/mteval/commit/7dea829), [`f217864`](https://github.com/png261/mteval/commit/f217864)).
- Chạy lại mỗi ô kill thêm bốn lần để tìm các ô không ổn định ([`dd5af8f`](https://github.com/png261/mteval/commit/dd5af8f), [`f217864`](https://github.com/png261/mteval/commit/f217864)).
- Phân tích lỗi cài sẵn, lỗi thật và độ lệch của tập mutant ([`283f0f5`](https://github.com/png261/mteval/commit/283f0f5)).
- *Viết:* báo cáo kiểm chứng và bản đề xuất sửa Mục III của bài báo ([`ffbc766`](https://github.com/png261/mteval/commit/ffbc766)); thiết kế lại slide cuối kỳ, cả năm phần ([PR #77](https://github.com/png261/mteval/pull/77), [#78](https://github.com/png261/mteval/pull/78), [#79](https://github.com/png261/mteval/pull/79), [#80](https://github.com/png261/mteval/pull/80), [#81](https://github.com/png261/mteval/pull/81)). Không viết chương nào của báo cáo tiểu luận.
- *Phần định hướng và kiểm soát:* xác định mục tiêu, duyệt kế hoạch và phương án chạy, kiểm tra lại số liệu và chịu trách nhiệm về nội dung. Cụ thể:
  - Mục tiêu: dựng lại năm chương trình SIR từ mã nguồn gốc rồi so với gói Zenodo theo từng tệp và từng ô kill.
  - Kế hoạch được duyệt trước mỗi lần chạy trên máy chủ (chạy ở đâu, cách làm, thời gian). Phương án đã duyệt: chạy trên máy chủ của nhóm bằng Docker, dùng đúng image của bản phát hành (`dc_sqlite`), cố định nhân CPU cho từng chương trình; khi chạy lại ô kill thì chia thành 8 container song song, mỗi container 1 nhân và 2 GB RAM.
  - Phương án đối chứng đã duyệt: dựng tcas thêm một lần trên image build độc lập, 141/141 tệp trùng từng byte; với schedule2, sửa tỉ lệ sinh cặp test từ 0,999 thành 1,00, số tệp trùng tăng từ 2.231 lên 6.316 trên 6.323.
  - Số liệu đã kiểm tra lại từ tệp kết quả, tỉ lệ ô kill trùng: tcas 100%, tot_info 99,999%, replace 97,75%, schedule 100%, schedule2 99,98%. Phần lệch của replace chủ yếu do mutant lúc crash lúc không: 19.156 ô (3,893%) không ổn định, nằm trong 60 mutant.
- *Phần dùng AI hỗ trợ:* Claude Code làm theo mục tiêu và kế hoạch đã duyệt ở trên. Cụ thể:
  - Viết script: chạy pipeline và đóng gói, so sánh gói và từng ô kill, chạy lại ô kill (`kill_repeat.py`), chấm lại các cách đo theo tám đáp án (`gt_sensitivity.py`).
  - Tìm và sửa lỗi: bộ sinh số ngẫu nhiên bị tạo lại ở mỗi bộ test nên mọi bộ giống nhau (phát hiện khi chạy thử, sửa trước khi chạy thật); script phân loại lỗi cài sẵn đọc nhầm chú thích thành mã.
  - Đề xuất: chạy lại mỗi ô kill thêm bốn lần để đánh dấu ô không ổn định; sửa hai dòng trong `sir_gen.py` cho schedule2.
  - Soạn bản nháp: báo cáo kiểm chứng, bản đề xuất sửa Mục III và slide cuối kỳ.
- *Bằng chứng:* log, script và kết quả trong [`runs/`](https://github.com/png261/mteval/tree/vietnnq-tcas-repro/runs), báo cáo trong [`vietnnq/`](https://github.com/png261/mteval/tree/vietnnq-tcas-repro/vietnnq) (nhánh `vietnnq-tcas-repro`).

**Dương Minh Đức** — trưởng nhóm nhỏ 2 (TV1)
- *Kết quả:* pipeline phân tích chính và lời giải đầu tiên cho ba RQ.
- Điều phối nhóm nhỏ 2; gộp kết quả TV1–TV3 và viết báo cáo Q1–Q3.
- Cài đặt các cách đo độ phủ, phủ vi sai (MC), k-MR, khoảng cách thực thi, baseline ngẫu nhiên và điểm đột biến chặt.
- Xây và chạy phân tích chính: lấy mẫu bộ test, chấm điểm, meta-metric, Hình 2, chi phí; kiểm tra meta-metric gộp và lỗi thật.
- Sửa cách tính tập mutant tối thiểu; viết bản đầu Mục IV–V.
- *Dùng AI:* dùng Claude (Anthropic) để rà soát mã các cách đo và meta-metric, viết bản sửa MS_mt_min và unit test, soạn phần chỉnh sửa bài báo bản tiếng Anh và đối chiếu số liệu với tệp kết quả. Đức chạy thí nghiệm, kiểm tra thay đổi trước khi commit và chịu trách nhiệm về nội dung.
- *Bằng chứng:* [nhánh `dmduc_20262087M`](https://github.com/png261/mteval/tree/dmduc_20262087M), [PR #26](https://github.com/png261/mteval/pull/26) (phân tích chính trên 11 hệ thống, Mục IV–V); commit [`957805a`](https://github.com/png261/mteval/commit/957805a) (độ phủ, MC, k-MR, khoảng cách thực thi), [`cfbb64f`](https://github.com/png261/mteval/commit/cfbb64f) (pipeline full_v1, baseline ngẫu nhiên và kích thước, điểm đột biến chặt), [`a486c03`](https://github.com/png261/mteval/commit/a486c03) (script và kết quả full_v1), [`aed00a7`](https://github.com/png261/mteval/commit/aed00a7) (bản đầu Mục IV–V), [`a6efe22`](https://github.com/png261/mteval/commit/a6efe22) (MS_mt_min từ kill chặt kèm unit test, meta-metric gộp, kiểm tra lỗi thật, kiểm tra dữ liệu; gộp qua [PR #51](https://github.com/png261/mteval/pull/51)), [`394aaa5`](https://github.com/png261/mteval/commit/394aaa5) (bài báo bản tiếng Anh: độ bền meta-metric, kiểm soát kích thước, lỗi thật); thư mục [`code/experiments/full_v1/`](https://github.com/png261/mteval/tree/main/code/experiments/full_v1).

**Nguyễn Đình Quang Anh** — thành viên nhóm nhỏ 2 (TV2)
- *Kết quả:* các kết luận được kiểm tra lại bằng một phân tích độc lập.
- Phụ trách chạy và đánh giá các cách đo vi sai và khoảng cách; các meta-metric quyết định và chẩn đoán.
- Xây phân tích kiểm tra chéo: so sánh với độ phủ dòng, bootstrap ghép cặp, hiệu chỉnh Holm, power, meta-regression cho RQ3.
- Viết trong báo cáo: Mục 3.3 (phương pháp thống kê), 5.2 (hai họ cách đo vi sai và khoảng cách), 5.4 (meta-metric và kiểm tra bằng đối chứng), 6.6 (kiểm tra chéo); trong slide: slide RQ3 về cơ chế vùng vi sai và các slide dự phòng về kiểm tra chéo; đoạn kiểm tra chéo ở RQ1 và RQ3 của bài báo.
- *Dùng AI:* dùng trợ lý AI (Kiro, mô hình Claude) để viết mã phân tích, soạn bản nháp văn bản và kiểm số; mọi số đều sinh từ script và được kiểm lại bằng `check_tables.py` và một lần chạy lại tcas.
- *Bằng chứng:* [kết quả và script kiểm tra](https://github.com/png261/mteval/tree/main/code/experiments/tv2_v5) (`python experiments/tv2_v5/check_tables.py`); commit [`1914fbb`](https://github.com/png261/mteval/commit/1914fbb) (so với độ phủ dòng, bootstrap ghép cặp, random effects), [`2812e7c`](https://github.com/png261/mteval/commit/2812e7c) (Mantel–Haenszel), [`4074de5`](https://github.com/png261/mteval/commit/4074de5) (lực, so sánh Bảng IV–V, hồi quy meta), [`f55869a`](https://github.com/png261/mteval/commit/f55869a) (commit kết quả), [`81c7ede`](https://github.com/png261/mteval/commit/81c7ede) (các mục báo cáo); [PR #27](https://github.com/png261/mteval/pull/27), [PR #44](https://github.com/png261/mteval/pull/44) và [PR #83](https://github.com/png261/mteval/pull/83).

**Nguyễn Đức Huy** — thành viên nhóm nhỏ 2 (TV3)
- *Kết quả:* meta-metric được đánh giá trên dữ liệu thật, không chỉ trên dữ liệu mẫu.
- Phụ trách chạy và đánh giá các cách đo dựa trên lỗi và đa dạng.
- Xây module phân tích gộp và bộ test cho meta-metric.
- Chạy meta-metric trên dữ liệu thật và các gói Zenodo; chạy đánh giá TV3 trên bản full v1 và viết báo cáo.
- *Dùng AI:* theo lịch sử git, một trong 13 commit của Huy có dòng `Co-Authored-By: Claude` (commit [`ca660a2`](https://github.com/png261/mteval/commit/ca660a2), gộp `main` vào nhánh `meta_metric` và chuyển tệp vào `code/`). Dòng này do nhóm trưởng ghi theo lịch sử git ngày 24/12/2026; Huy chưa tự khai phần dùng AI.
- *Bằng chứng:* [nhánh `meta_metric`](https://github.com/png261/mteval/tree/meta_metric) (commit [`93f7165`](https://github.com/png261/mteval/commit/93f7165) và [`77187a9`](https://github.com/png261/mteval/commit/77187a9)), script [`run_tv3_evaluation.py`](https://github.com/png261/mteval/blob/main/code/experiments/run_tv3_evaluation.py) và [`run_tv3_full_v1.py`](https://github.com/png261/mteval/blob/main/code/experiments/run_tv3_full_v1.py).

## Báo cáo, slide và phần dùng AI

Bảng dưới lấy từ lịch sử git của kho tính đến 23/12/2026 (`git log -- report presentations/final_report`) và từ các ghi chú `\owner{}` trong nguồn báo cáo.

| Phần | Người viết | Bằng chứng |
|:---|:---|:---|
| Báo cáo, Chương 1–7 và phụ lục (bản đầu, bố cục, bản tiếng Anh) | Nguyễn Hữu Phương | [PR #40](https://github.com/png261/mteval/pull/40), [PR #72](https://github.com/png261/mteval/pull/72) |
| Báo cáo, Mục 3.3, 5.2, 5.4 và 6.6 (phân tích kiểm tra chéo) | Nguyễn Đình Quang Anh | [PR #44](https://github.com/png261/mteval/pull/44), commit [`81c7ede`](https://github.com/png261/mteval/commit/81c7ede) |
| Báo cáo, bản tiếng Việt, đồng bộ bảng và hình, Mục 7.3 | Nguyễn Khánh Chi | commit [`01b583c`](https://github.com/png261/mteval/commit/01b583c), [`1556dbf`](https://github.com/png261/mteval/commit/1556dbf) |
| Slide cuối kỳ, bản đầu | Nguyễn Hữu Phương | [PR #40](https://github.com/png261/mteval/pull/40), [PR #66](https://github.com/png261/mteval/pull/66) |
| Slide về kiểm tra chéo | Nguyễn Đình Quang Anh | commit [`4fe9775`](https://github.com/png261/mteval/commit/4fe9775) |
| Slide cuối kỳ, thiết kế lại năm phần | Nguyễn Nho Quốc Việt | [PR #77](https://github.com/png261/mteval/pull/77)–[PR #81](https://github.com/png261/mteval/pull/81) |

**Phần dùng AI.** AI hỗ trợ soạn thảo, dịch, định dạng LaTeX và viết script; công cụ là Claude Code, riêng phần kiểm tra chéo dùng Kiro. Trong lịch sử của nhánh `main` tại commit `bf01f2c`, số commit mang dòng `Co-Authored-By: Claude` là 17/23 với `report/`, 6/15 với `presentations/final_report/` và 112/137 với `paper/`; đây là cận dưới. Phạm vi và cách kiểm tra nêu ở [AI_USAGE.md](AI_USAGE.md). Người đứng tên commit đọc lại và chịu trách nhiệm về nội dung.

## Quá trình

| Giai đoạn | Thời gian | Nội dung | Kết quả |
|:---|:---|:---|:---|
| 1. Tìm hướng nghiên cứu | Đầu tháng 11 | Đọc và trình bày tài liệu về kiểm thử biến hình, độ đủ của bộ test, mutation testing | Chốt hướng kiểm chứng Metamorphic Coverage (Ba và cộng sự, ISSTA 2026); tìm ba lỗ hổng của bài gốc |
| 2. Báo cáo tiến độ 1 | Tuần 16/11 | Trình bày ba lỗ hổng và ba RQ ban đầu | Quyết định chuyển sang xây benchmark MTEval; chia hai nhóm nhỏ; framework `mteval` bản đầu |
| 3. Báo cáo tiến độ 2 | Tuần 23/11 | Trình bày MTEval: ba RQ mới, 6 gói dữ liệu đầu, kết quả sơ bộ | Chia TV1–TV3 trong nhóm nhỏ 2; chốt schema gói dữ liệu v1 |
| 4. Bộ dữ liệu và thực nghiệm | 30/11–10/12 | Kiểm chứng dữ liệu; thống nhất kill matrix chặt; chạy phân tích chính | 11 hệ thống; toàn bộ mutant của SQLite và DuckDB; công khai dữ liệu trên Zenodo (09/12); bản nháp Mục III–V; review lần 2 |
| 5. Hoàn thiện bài báo | 13/12–19/12 | Sắp xếp theo ba RQ; review kiểm tra chéo; rút gọn bài | Bản v3 của bài báo |
| 6. Báo cáo và slide | 20/12 | Viết báo cáo tiểu luận và slide trình bày cuối kỳ; nộp lần 3 | Báo cáo (PDF và nguồn), slide cuối kỳ, hồ sơ kiểm chứng và đề xuất nghiên cứu tiếp theo |
| 7. Sửa theo góp ý lần 3 | 22/12–24/12 | Thiết kế lại slide; sửa bài báo, báo cáo và slide theo góp ý; đưa điểm từng bộ test vào kho | Bản cuối của bài báo, báo cáo và slide; bảng giải trình mục 6 |