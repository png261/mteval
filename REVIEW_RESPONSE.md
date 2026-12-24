# Giải trình tiếp thu nhận xét của giảng viên

Nhóm KHMT-05, đề tài KH-01 (MTEval). Cập nhật ngày 24/12/2026.

Tài liệu này gộp các nhận xét của thầy ở bốn lần đánh giá (đến ngày 15/12/2026), yêu cầu riêng cho MTEval trong thông báo học phần, và góp ý sau lần nộp thứ ba (nhận ngày 22/12/2026, mục 6). Góp ý lặp lại qua nhiều lần được gộp thành một dòng. Số bảng và số mục theo bản IEEE hiện tại. Bảng IV trong nhận xét lần bốn nay là Bảng VII.

Trạng thái: **Xong**, **Một phần** (còn việc, ghi rõ ở cột giữa), **Chưa**.

## 1. Việc ưu tiên trong thông báo học phần

| # | Yêu cầu | Nhóm đã làm | Xem ở | Trạng thái |
|:-:|:---|:---|:---|:---|
| 1 | Rà soát độ phân giải của bootstrap và Holm | Kiểm định cũ không thể có ý nghĩa: B = 1.000 cho p nhỏ nhất khoảng 0,002, mà Holm nhân với 46 đến 122 phép so sánh mỗi hệ thống. Vì vậy kết quả "0/887" cũ không dùng được làm bằng chứng. | [`per_system_test.py`](code/experiments/full_v1/per_system_test.py), Mục IV | Xong |
| 2 | Tính lại các kiểm định | B = 10.000, Holm trên nhiều nhất 4 cách đo mỗi hệ thống, p nhỏ nhất sau Holm là 0,0008. Kết quả: 9/36 phép so sánh có ý nghĩa, gồm cả bốn kết quả của MC. | Mục V-A, Bảng X, [`per_system_test.csv`](code/experiments/full_v1/results/meta_v3/per_system_test.csv) | Xong |
| 3 | Thống nhất phân tích theo tổ hợp MR | Phần gộp và phần tách nay tính trên cùng một tập bộ test (150 bộ cho mỗi MR). Mức thay đổi: MC +0,16 [-0,08; +0,39], BCMD +0,26 [+0,06; +0,47], TSDm -0,13 [-0,39; +0,13]. Chỉ CI của BCMD không chứa 0. | Mục V-B, Bảng IX, [`pooling_m1.csv`](code/experiments/full_v1/results_combo/meta/pooling_m1.csv) | Xong |
| 4 | Đánh giá độ nhạy theo từng hệ thống | Bỏ lần lượt từng hệ thống rồi tính lại. Nhãn kết luận của cả bốn cách đo giữ nguyên. Độ lớn thì có đổi: Δτ trung bình của MC từ +0,05 còn +0,01 khi bỏ replace. | Mục V-A, [`rq1_leave_one_out.csv`](code/experiments/full_v1/results/meta_v3/rq1_leave_one_out.csv) | Xong |

## 2. Số liệu và khả năng tái lập

| # | Góp ý | Nhóm đã làm | Xem ở | Trạng thái |
|:-:|:---|:---|:---|:---|
| 5 | Quy mô benchmark có nhiều phiên bản (5, 11, 12 hệ thống) | Thống nhất 11 hệ thống, 52.092 cặp, 49.604 cặp hợp lệ, 44.403 mutant. Catalog được lấy từ gói dữ liệu và có test so với bảng tổng kết. | Bảng III, [`catalog.json`](code/mteval/data/catalog.json) | Xong |
| 6 | Kết quả không truy nguyên được, Bảng V (bản cũ) không có dữ liệu | Đã đưa kết quả vào kho. Bảng V cũ không còn trong bài, dữ liệu và script kiểm tra của nó vẫn giữ. Lệnh tái tạo bảng cũ và Bảng V hiện tại đều ghi trong `REPRODUCIBILITY.md`. | [`results/`](code/experiments/full_v1/results/), [`tv2_v5/`](code/experiments/tv2_v5/), [`REPRODUCIBILITY.md`](code/docs/REPRODUCIBILITY.md) | Xong |
| 7 | Chạy lại Bảng IV (nay là Bảng VII) từ mã sạch | Nhóm chạy lại từ commit `d3ff6a9` của kho công khai `mteval-bench/mteval` (không có tệp sửa) với dữ liệu tải lại từ Zenodo. Bảng sinh ra giống hệt bản trong kho. Trong 90.720 giá trị τ_b, sai khác lớn nhất là 0,0005 và 68 giá trị lệch quá 10⁻⁶. Các tệp trong `results/` vẫn là của lần chạy gốc, nên bản ghi nguồn gốc của lần chạy sạch để riêng. Nhóm chưa chạy lại `results_combo/` (phần theo tổ hợp MR) theo cách này. Cột Z3 sau đó được tính lại vì lý do ở dòng 8. | [`provenance_clean_rerun.txt`](code/experiments/full_v1/results/provenance_clean_rerun.txt), [`SUMMARY.md`](code/experiments/full_v1/results/SUMMARY.md) | Xong |
| 8 | Z3: 96 hay 125 mutant bị kill | 29 mutant chỉ bị kill trên cặp SAE, nên có hai số. Khi rà lại ngày 20/12, nhóm thấy bài viết rằng MS không tính các kill này, nhưng script chấm điểm vẫn tính. Nhóm đã sửa mã và tính lại mọi số có dùng Z3 theo 96 mutant. Δτ của BCMD trên Z3 giảm từ +0,16 còn +0,04, nên BCMD không còn giúp ích ở hệ thống nào. Kết luận của RQ1 không đổi. | Mục III, IV, V, [`evidence/`](evidence/README.md) | Xong |
| 9 | Phân tích lực thống kê | Cần khoảng 133 hệ thống để CI của lợi thế trung bình của MC loại được 0 với lực 80%. Bài báo nêu cận trên của CI như lợi ích lớn nhất mà dữ liệu còn cho phép. | Mục VI-B | Xong |
| 10 | So τ_b trên cùng tập hệ thống, CI của DerSimonian-Laird quá hẹp | Phân tích chính so từng cặp trong mỗi hệ thống rồi lấy trung bình với CI theo phân phối t, hệ thống là đơn vị. DerSimonian-Laird chỉ còn để mô tả. Nhóm cũng tính lại trên 8 và 6 hệ thống mà các cách đo cùng xác định, và không nhãn nào đổi. | Mục IV, V-A, Bảng V, [`rq1_common_systems.csv`](code/experiments/full_v1/results/meta_v3/rq1_common_systems.csv) | Xong |
| 11 | Lệnh tái lập nhanh trên tcas | Có lệnh Docker và lệnh chạy trực tiếp, khoảng 15 phút. | [`REPRODUCIBILITY.md`](code/docs/REPRODUCIBILITY.md) | Xong |

## 3. Câu hỏi nghiên cứu và đóng góp

| # | Góp ý | Nhóm đã làm | Xem ở | Trạng thái |
|:-:|:---|:---|:---|:---|
| 12 | Bài không có RQ, RQ đổi nhiều lần | Bài có ba RQ, mỗi RQ có quy tắc kết luận và câu trả lời. Mục V chia theo RQ. | Mục I, IV, V | Xong |
| 13 | Câu "quy tắc định trước khi chạy" không có bằng chứng | Đã bỏ. Bài ghi rõ thực nghiệm không được đăng ký trước và các quy tắc chính chốt ngày 18/12/2026, sau khi có kết quả sơ bộ; phần lỗi cài sẵn và hai đặc điểm thêm của RQ3 được bổ sung sau đó. | Mục IV | Xong |
| 14 | RQ4 về lỗi khác mutant | Đã thêm bảng và đoạn riêng ở cuối RQ1 trong Mục V. Nhóm giữ ba RQ, không tách thành RQ4, vì bằng chứng còn yếu. Trên 7 chương trình SIR với lỗi cài sẵn, cả bốn CI đều chứa 0, và bài ghi rõ bằng chứng yếu vì có ít lỗi. Kết quả SQLite 1/83 lỗi thật được báo trong bài. Kết quả Defect4MR không đưa vào bài vì đó là bộ dữ liệu khác. | Mục V-A, Bảng VIII | Xong |
| 15 | RQ3 cần kiểm tra thêm đặc điểm của hệ thống | Đã thử ba đặc điểm: tỷ lệ cặp giống hệt, tỷ lệ mutant được chạy tới, tỷ lệ mutant chỉ bị kill qua crash hoặc timeout. Không đặc điểm nào dự báo được lợi thế. | Mục V-C, Bảng X, Mục 6 của báo cáo | Xong |
| 16 | Đóng góp mới mô tả việc làm, chưa nêu phát hiện | Nhóm giữ hai đóng góp (benchmark và framework; đánh giá lại có kiểm soát) và thêm số liệu, gồm cả 132 lỗi cài sẵn, 83 lỗi thật và DOI. Nội dung C2–C4 trong mẫu của thầy nằm trong đóng góp thứ hai. Mục VI-A có thêm đoạn "khi nào nên dùng MC". | Mục I | Xong |
| 17 | C_diff_entropy và C_sub là độ đo tự đặt | Đã bỏ khỏi bài. | Bảng II | Xong |
| 18 | Thiếu mục triết lý khoa học | Đã viết Mục 1.5 của báo cáo. Mục IV của bài nêu tính bác bỏ được của thực nghiệm. | [Mục 1.5](report/vi/chapters/01-introduction/5-scientific-philosophy-research.tex) | Xong |

## 4. Tài liệu nghiên cứu

| # | Góp ý | Nhóm đã làm | Xem ở | Trạng thái |
|:-:|:---|:---|:---|:---|
| 19 | Câu về Ba và cộng sự ở Mục I chưa đúng | Đã sửa: bài gốc còn so với độ phủ nhánh và hàm, nhưng chỉ về độ nhạy. | Mục I, Bảng I | Xong |
| 20 | MTcoverage chưa đối chiếu với bài gốc | Chưa đối chiếu được: nhóm chỉ đọc được phần tóm tắt, không có công thức. Vì vậy nhóm bỏ MTcoverage khỏi phần kết quả, và bài ghi rõ lý do. | Mục II-B | Xong |
| 21 | Chưa tra được CPMT và SAME | Cả hai DOI đều có thật và khớp tên bài: 10.1016/j.infsof.2025.107975 và 10.1016/j.infsof.2026.108069. Danh mục tài liệu của mọi bản bài báo và của báo cáo nay in cả DOI. | [`references.bib`](paper/content/references.bib) | Xong |
| 22 | Không có quy trình tìm tài liệu | Tìm trên OpenAlex và arXiv ngày 20/12/2026, 95 kết quả, có quyết định sàng lọc cho từng bài. Việc tìm được làm sau khi khẳng định về tính mới đã được viết, và 45 bài bị loại chỉ qua tiêu đề; cả hai điều này nay được ghi rõ. 30 bài gần chủ đề đều đã được xét theo tóm tắt (7 bài đọc bổ sung ngày 23/12), không bài nào đạt tiêu chí. Quy trình nằm ở Mục 2.1 của báo cáo; phụ lục tương ứng của bài báo có trong nguồn (`paper/content/*/sections/09-appendix-search.tex`) nhưng chưa được đưa vào bản PDF. Ngày 24/12 tìm thêm trên IEEE Xplore (22 kết quả, đều đã có trong 95 bài) và ACM DL (25 kết quả, 7 bài mới, không bài nào đạt tiêu chí). Chưa tìm trên Scopus vì nhóm không có quyền truy cập. | [`references/`](references/README.md), Mục 2.1 của báo cáo | Một phần |

## 5. Công bố và dọn kho

| # | Góp ý | Nhóm đã làm | Xem ở | Trạng thái |
|:-:|:---|:---|:---|:---|
| 23 | Khai báo dùng công cụ AI | Có đoạn khai báo trong bài. Tệp `AI_USAGE.md` ở gốc kho mã ghi chi tiết. | Lời cảm ơn, `AI_USAGE.md` | Xong |
| 24 | Bảng cũ trong `experiments/outputs/`, ngôn ngữ quảng bá, tài liệu cũ | Đã xóa các bảng cũ và script sinh ra chúng (một số tệp kết quả của các lần chạy đầu vẫn còn trong `code/experiments/outputs/`, có README ghi rõ là bản cũ, bài không dùng), bỏ "premier", "industrial-grade", sửa `PROTOCOL.md`. Đã gỡ module `noether` và gatekeeper (lệnh `mteval gatekeeper`, ngưỡng mặc định chưa kiểm chứng) khỏi mã, vì bài và thực nghiệm không dùng. | [`code/`](code/), [`CHANGELOG.md`](CHANGELOG.md) | Xong |
| 25 | Xác nhận thu hồi token Zenodo cũ | Mã không còn chứa token (đọc từ biến môi trường `ZENODO_TOKEN`). Chủ tài khoản Zenodo xác nhận ngày 20/12/2026 đã thu hồi token cũ, nên token còn trong lịch sử git không dùng được nữa. | [`CHANGELOG.md`](CHANGELOG.md) | Xong |
| 26 | Lọc mutant tương đương | So code đã tối ưu của từng mutant với bản gốc trên cả 11 hệ thống (Trivial Compiler Equivalence). Trong 44.403 mutant có 230 mutant tương đương, 93 mutant được chạy tới, không mutant nào bị kill. Mẫu số của MS chỉ gồm mutant bị kill, nên loại chúng không làm đổi MS. Cách này chỉ tìm được một phần mutant tương đương. | Mục VI-B, [`equivalent_summary.csv`](code/experiments/full_v1/results/equivalent/equivalent_summary.csv) | Xong |
| 27 | Mẫu e-Informatica, bản ẩn danh, thư gửi biên tập, arXiv | Chưa làm. Nhóm chờ trao đổi với thầy về nơi nộp trước khi gửi bài đi đâu. | [`research/`](research/README.md) | Chưa |
| 28 | Báo cáo tiểu luận còn nhiều chỗ TODO | Báo cáo đủ 7 chương và 4 phụ lục, bản PDF không còn chỗ TODO. Bảng phân công lấy từ [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md), Phụ lục D khai báo công cụ AI theo [`AI_USAGE.md`](AI_USAGE.md). | [`report/vi/main.pdf`](report/vi/main.pdf) | Xong |

## 6. Góp ý sau lần nộp thứ ba (bản nộp `b275989`, sửa ngày 23/12/2026)

Các thay đổi của mục này nằm trong các pull request [PR #83](https://github.com/png261/mteval/pull/83) (phần kiểm tra chéo, Nguyễn Đình Quang Anh), [PR #85](https://github.com/png261/mteval/pull/85) (các phần còn lại), [PR #84](https://github.com/png261/mteval/pull/84) (dòng của Vũ Thị Hạnh Trang trong `CONTRIBUTIONS.md`) và [PR #86](https://github.com/png261/mteval/pull/86) (dấu phẩy thập phân trong bản tiếng Việt). Các dòng trong `CONTRIBUTIONS.md` của từng thành viên được cập nhật tiếp ở [PR #90](https://github.com/png261/mteval/pull/90), [PR #92](https://github.com/png261/mteval/pull/92) và [PR #94](https://github.com/png261/mteval/pull/94). Trong 12 góp ý, 10 đã xong và 2 xong một phần (32 và 37).

| # | Góp ý | Nhóm đã làm | Xem ở | Trạng thái |
|:-:|:---|:---|:---|:---|
| 29 | k-MR: bộ test rút cặp độc lập theo MR, nên ít đầu vào nguồn đi với nhiều MR | Đếm trên 300 bộ test 100 cặp của tám hệ thống có k-MR: trung bình 0,8 đến 6,0 đầu vào có từ hai MR, dưới 0,2 đầu vào có từ ba MR. Kết luận về k-MR nay ghi rõ chỉ áp dụng cho các bộ test như vậy. | Bài: Mục V-A, VI-B, VII; báo cáo: Mục 5.5 (bảng mới), 6.2, 6.5, 7.2; slide 3.5 và 4.2; [`kmr_source_overlap.csv`](code/experiments/full_v1/results/meta_v3/kmr_source_overlap.csv) | Xong |
| 30 | Kết quả kiểm tra chéo +0,18 chưa có trong bài | Thêm một đoạn ở RQ1: +0,18 [+0,07; +0,30], p = 0,005, Holm trên 17 cách đo 0,085, trên 9 cách đo đã công bố 0,048, trên họ bốn cách đo 0,021, và ba lý do không dựa vào nó (họ phép thử không chốt trước; mốc là độ phủ dòng; trong từng MR còn +0,04 [-0,05; +0,14]). Phần này do Quang Anh viết (PR #83). Báo cáo không còn viết kiểm tra chéo "xác nhận" RQ1. | Bài: Mục V-A; báo cáo: Mục 6.6 | Xong |
| 31 | Khuyến nghị dùng độ phủ nhánh trong khi τ_b của nó chỉ 0,09 | Nêu 0,09 [0,05; 0,14] cạnh mọi khuyến nghị; lý do chọn là rẻ, có sẵn công cụ và chưa cách đo nào hơn. Phát hiện "mọi cách đo tương quan thấp khi cùng kích thước" được đưa vào phần mở đầu và kết luận. | Bài: Mục I, V-A, VI-A, VII; báo cáo: Mục 6.2, 6.5, 7.1; slide 4.2, 4.9, 5.1 | Xong |
| 32 | Chưa trích Chen và cộng sự (ASE 2020); rà Zhang và cộng sự (ICST 2019) | Đọc toàn văn hai bài. Trích ở phần tổng quan và trả lời từng luận điểm ở phần đe dọa tính hợp lệ: ba luận điểm áp dụng cho thiết kế của nhóm, hai luận điểm dựa trên kết quả nhị phân của từng lỗi thì không. Kiểm phân bố MS ở k = 100: không dồn về 0; riêng tot_info dồn về phía 1. Phép so theo xác suất phát hiện lỗi mà Chen đề xuất chưa làm. | Bài: Mục I, II-D, VI-B; báo cáo: Mục 3.2, 6.5, 7.2; [`review3_checks.csv`](code/experiments/full_v1/results/meta_v3/review3_checks.csv) | Một phần |
| 33 | Chỉ nêu 133 hệ thống | Nêu cả hai số: 133 với lợi thế 0,046 và khoảng 28 với lợi thế 0,10. | Bài: Mục VI-B, VII; báo cáo: Mục 6.5; slide 4.9 | Xong |
| 34 | RQ2: CI của BCMD chưa hiệu chỉnh | Ghi p sau Holm trên 19 mức thay đổi (0,32), gọi kết quả gộp là thăm dò, và tách ngưỡng độ lớn 0,1 khỏi mức chắc chắn. | Bài: Mục V-B, VII; báo cáo: Mục 6.3, 6.5 | Xong |
| 35 | Bảy trong 11 hệ thống thuộc SIR | Thêm phân tích gộp SIR thành một đơn vị (MC +0,09 [-0,05; +0,23], BCMD -0,04 [-0,13; +0,06], nhãn giữ nguyên). Giới hạn kết luận về TSDm (chỉ SIR) và k-MR (SIR và grep). | Bài: Mục VI-B; báo cáo: Mục 6.5 | Xong |
| 36 | Không có điểm từng bộ test trong kho | Tải lại 11 gói, chấm lại và đưa vào kho điểm ở k = 100, m = M_s (11 × 300 dòng) và điểm của phân tích gộp MR. `per_system_test.py` và `pooling_m1.py` đọc các tệp này khi không có dữ liệu, nên chạy được từ bản clone. Ghi rõ các tệp còn lại của `results_combo` chưa được sinh lại từ mã sạch. | [`REPRODUCE.md`](code/REPRODUCE.md) mục 2, [`scores_main_k100.csv.gz`](code/experiments/full_v1/results/scores_main_k100.csv.gz) | Xong |
| 37 | `CONTRIBUTIONS.md` thiếu liên kết; chưa ghi ai viết báo cáo, slide, phần dùng AI; số chương trình SIR | Mỗi người có ít nhất hai liên kết tới PR, nhánh hoặc commit. Thêm bảng người viết từng phần báo cáo và slide theo lịch sử git, và số commit có AI hỗ trợ. Số chương trình SIR: năm chương trình được đối chiếu từng ô kill (như bài viết); print_tokens được dựng lại nhưng chưa đối chiếu từng ô. | [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) | Một phần: năm thành viên đã tự sửa và xác nhận dòng của mình qua pull request (Quang Anh #83, Hạnh Trang #84, Khánh Chi #90, Quốc Việt #92, Minh Đức #94); dòng của Đức Huy do nhóm trưởng viết từ lịch sử git. Dòng *Dùng AI* của Hạnh Trang và Đức Huy do nhóm trưởng ghi theo lịch sử git, hai thành viên chưa tự khai |
| 38 | Tag không thấy trong gói zip | Bản cuối mang hai tag có chú thích trỏ tới cùng một commit trên nhánh `main`, đặt ngày 24/12/2026 sau khi gộp mọi pull request: `IT5440-FINAL-20261220` (tên theo bản góp ý) và `IT5440-FINAL-20261223` (tên theo thông báo chung); tag `IT5440-R3-20261220` giữ nguyên. Gói zip tạo bằng `git archive` từ tag `IT5440-FINAL-20261220`. Tên tag, mã commit và đường dẫn được gửi thầy trong thông báo hoàn thành. | [`CHANGELOG.md`](CHANGELOG.md) | Xong |
| 39 | Câu chữ và số liệu (mục 3 của góp ý) | Sửa mã nhóm thành KHMT-05, ngày nộp 24/12, Mục 6.6, liên kết báo cáo, câu về mutant tối thiểu, CI khi gộp MR, 0,13 và 0,12 trong README, phiên bản Python. Báo cáo tiếng Việt dùng một kiểu số (dấu chấm thập phân, dấu phẩy phân nhóm) và một cách dịch "lỗi cài sẵn". | [`CHANGELOG.md`](CHANGELOG.md) | Xong |
| 40 | Tóm tắt dài; nhật ký tìm kiếm; PDF toàn văn | Tóm tắt còn 249 từ (không tính hai dòng liên kết mã nguồn và dữ liệu). Nhật ký ghi rõ việc tìm làm sau khi viết khẳng định về tính mới và 45/95 bài loại qua tiêu đề; bảy bài gần nhất đã được đọc tóm tắt, không bài nào đạt tiêu chí. Đã gỡ 12 PDF của tác giả khác khỏi `references/`, thay bằng DOI (các tệp vẫn còn trong lịch sử git). | Bài: tóm tắt; báo cáo: Mục 2.1; [`references/`](references/README.md) | Xong |
