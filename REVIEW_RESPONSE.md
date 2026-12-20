# Giải trình tiếp thu nhận xét của giảng viên

Nhóm KMHMT-05, đề tài KH-01 (MTEval). Cập nhật ngày 20/12/2026.

Tài liệu này gộp các nhận xét của thầy ở bốn lần đánh giá (lần gần nhất ngày 15/12/2026) và yêu cầu riêng cho MTEval trong thông báo học phần. Góp ý lặp lại qua nhiều lần được gộp thành một dòng. Số bảng và số mục theo bản IEEE hiện tại. Bảng IV trong nhận xét lần bốn nay là Bảng VII.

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
| 7 | Chạy lại Bảng IV (nay là Bảng VII) từ mã sạch | Nhóm chạy lại từ commit `d3ff6a9` của kho công khai (không có tệp sửa) với dữ liệu tải lại từ Zenodo. Bảng IV sinh ra giống hệt bản trong kho. Trong 90.720 giá trị τ_b, sai khác lớn nhất là 0,0005 và 68 giá trị lệch quá 10⁻⁶. Các tệp trong `results/` vẫn là của lần chạy gốc, nên bản ghi nguồn gốc của lần chạy sạch để riêng. Nhóm chưa chạy lại `results_combo/` (phần theo tổ hợp MR) theo cách này. Cột Z3 sau đó được tính lại vì lý do ở dòng 8. | [`provenance_clean_rerun.txt`](code/experiments/full_v1/results/provenance_clean_rerun.txt), [`SUMMARY.md`](code/experiments/full_v1/results/SUMMARY.md) | Xong |
| 8 | Z3: 96 hay 125 mutant bị kill | 29 mutant chỉ bị kill trên cặp SAE, nên có hai số. Khi rà lại ngày 20/12, nhóm thấy bài viết rằng MS không tính các kill này, nhưng script chấm điểm vẫn tính. Nhóm đã sửa mã và tính lại mọi số có dùng Z3 theo 96 mutant. Δτ của BCMD trên Z3 giảm từ +0,16 còn +0,04, nên BCMD không còn giúp ích ở hệ thống nào. Kết luận của RQ1 không đổi. | Mục III, IV, V, [`evidence/`](evidence/README.md) | Xong |
| 9 | Phân tích lực thống kê | Cần khoảng 133 hệ thống để CI của lợi thế trung bình của MC loại được 0 với lực 80%. Bài báo cận trên của CI như lợi ích lớn nhất mà dữ liệu còn cho phép. | Mục VI-B | Xong |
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
| 22 | Không có quy trình tìm tài liệu | Tìm trên OpenAlex và arXiv ngày 20/12/2026, 95 kết quả, có quyết định sàng lọc cho từng bài. Quy trình nằm ở Mục 2.1 của báo cáo, bài báo không nhắc tới. Phụ lục cho bản tạp chí đã soạn sẵn. Chưa tìm trực tiếp trên IEEE Xplore, ACM DL và Scopus. | [`references/`](references/README.md), Mục 2.1 của báo cáo | Một phần |

## 5. Công bố và dọn kho

| # | Góp ý | Nhóm đã làm | Xem ở | Trạng thái |
|:-:|:---|:---|:---|:---|
| 23 | Khai báo dùng công cụ AI | Có đoạn khai báo trong bài. Tệp `AI_USAGE.md` ở gốc kho mã ghi chi tiết. | Lời cảm ơn, `AI_USAGE.md` | Xong |
| 24 | Bảng cũ trong `experiments/outputs/`, ngôn ngữ quảng bá, tài liệu cũ | Đã xóa các bảng cũ và script sinh ra chúng, bỏ "premier", "industrial-grade", sửa `PROTOCOL.md`. Đã gỡ module `noether` và gatekeeper (lệnh `mteval gatekeeper`, ngưỡng mặc định chưa kiểm chứng) khỏi mã, vì bài và thực nghiệm không dùng. | [`code/`](code/), [`CHANGELOG.md`](CHANGELOG.md) | Xong |
| 25 | Xác nhận thu hồi token Zenodo cũ | Mã không còn chứa token (đọc từ biến môi trường `ZENODO_TOKEN`). Chủ tài khoản Zenodo xác nhận ngày 20/12/2026 đã thu hồi token cũ, nên token còn trong lịch sử git không dùng được nữa. | [`CHANGELOG.md`](CHANGELOG.md) | Xong |
| 26 | Lọc mutant tương đương | So code đã tối ưu của từng mutant với bản gốc trên cả 11 hệ thống (Trivial Compiler Equivalence). Trong 44.403 mutant có 230 mutant tương đương, 93 mutant được chạy tới, không mutant nào bị kill. Mẫu số của MS chỉ gồm mutant bị kill, nên loại chúng không làm đổi MS. Cách này chỉ tìm được một phần mutant tương đương. | Mục VI-B, [`equivalent_summary.csv`](code/experiments/full_v1/results/equivalent/equivalent_summary.csv) | Xong |
| 27 | Mẫu e-Informatica, bản ẩn danh, thư gửi biên tập, arXiv | Chưa làm. Nhóm chờ trao đổi với thầy về nơi nộp trước khi gửi bài đi đâu. | [`research/`](research/README.md) | Chưa |
| 28 | Báo cáo tiểu luận còn nhiều chỗ TODO | Báo cáo đủ 7 chương và 4 phụ lục, bản PDF không còn chỗ TODO. Bảng phân công lấy từ [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md), Phụ lục D khai báo công cụ AI theo [`AI_USAGE.md`](AI_USAGE.md). | [`report/main.pdf`](report/main.pdf) | Xong |
