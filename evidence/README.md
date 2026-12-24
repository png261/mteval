# Hồ sơ kiểm chứng kết quả khoa học

Bảng dưới đây nối mỗi khẳng định chính của bài báo với dữ liệu nguồn và chương trình tái lập. Số bảng theo bản IEEE hiện tại. Cập nhật ngày 23/12/2026.

## Cách kiểm và ý nghĩa trạng thái

| Trạng thái | Ý nghĩa |
|:---|:---|
| Đã kiểm chứng | Nhóm đã chạy lại chương trình và kết quả khớp với số trong bài. |
| Thăm dò | Số đã tính lại và khớp, nhưng phân tích được nghĩ ra sau khi có kết quả chính, hoặc dữ liệu quá ít để kết luận. |
| Chưa kiểm chứng | Chưa tính lại được, hoặc đã thấy chỗ lệch cần sửa. |

Những lần kiểm đã làm:

- **Từ τ_b của từng hệ thống đến bảng trong bài** (20/12). Chạy lại các script trên một bản sao của kho. 43 tệp CSV khớp, sai khác lớn nhất 4 × 10⁻¹⁶, các tệp bảng LaTeX giống hệt.
- **Từ gói dữ liệu Zenodo đến τ_b, 7 chương trình SIR** (18/12). Khớp đến 4 chữ số thập phân.
- **Điểm của độ phủ nhánh và bốn cách đo chính, đủ 11 hệ thống** (19/12). 36 giá trị Δτ khớp, sai khác dưới 10⁻⁷.
- **Số đếm ở dòng 1, 2 và 15** (20/12). Cộng lại từ [`SUMMARY.md`](../code/experiments/full_v1/results/SUMMARY.md). Riêng số 125 và 96 của Z3 đếm lại từ gói dữ liệu.
- **Điểm từng bộ test ở k = 100, m = M_s, đủ 11 hệ thống** (23/12). Tải lại 11 gói từ Zenodo, sinh lại bộ test và chấm lại độ phủ nhánh, độ phủ dòng và bốn cách đo chính. τ_b khớp với [`table4_rq1.csv`](../code/experiments/full_v1/results/meta/table4_rq1.csv) (sai khác 0 trên tám hệ thống nhỏ, dưới 10⁻⁶ trên cả 11). Điểm được lưu ở [`scores_main_k100.csv.gz`](../code/experiments/full_v1/results/scores_main_k100.csv.gz).
- **Chạy lại toàn bộ Bảng VII từ mã sạch** (20/12, commit `d3ff6a9` của kho công khai `mteval-bench/mteval`, dữ liệu từ Zenodo, đủ 11 hệ thống). Bảng LaTeX giống hệt bản trong kho. Trong 90.720 giá trị τ_b, sai khác lớn nhất là 0,0005. Lần chạy này dùng đáp án cũ của Z3, cột Z3 được tính lại sau đó.

## Bảng đối chiếu

Thư mục gốc của cột "Dữ liệu nguồn" và "Chương trình" là [`code/experiments/full_v1/`](../code/experiments/full_v1/), trừ khi ghi khác; mỗi tên tệp là một liên kết. Toàn bộ thực nghiệm: [`code/experiments/`](../code/experiments/), kết quả của phân tích chính: [`full_v1/results/`](../code/experiments/full_v1/results/).

| STT | Khẳng định khoa học | Bảng/hình trong bài | Dữ liệu nguồn | Chương trình tái lập | Trạng thái kiểm chứng |
|:-:|:---|:---|:---|:---|:---|
| 1 | Bộ dữ liệu có 11 hệ thống, 52.092 cặp (49.604 hợp lệ), 44.403 mutant | Bảng III | Zenodo [10.5281/zenodo.24424157](https://doi.org/10.5281/zenodo.24424157), [`results/SUMMARY.md`](../code/experiments/full_v1/results/SUMMARY.md) | [`audit_dataset.py`](../code/experiments/full_v1/audit_dataset.py) | Đã kiểm chứng |
| 2 | 2.295 mutant bị kill khi bỏ crash, timeout và cặp SAE của Z3 | Bảng III | như trên | [`audit_dataset.py`](../code/experiments/full_v1/audit_dataset.py) | Đã kiểm chứng |
| 3 | Chạy lại ngẫu nhiên 2.200 ô kill, 2.185 ô trùng | Bảng IV | `subject_meta.json` trong từng gói | [`code/factory/release_v1/`](../code/factory/release_v1/) | Đã kiểm chứng |
| 4 | RQ1: không cách đo nào tốt hơn độ phủ nhánh một cách đáng tin. MC +0,05 [-0,08; +0,17], BCMD -0,05 [-0,13; +0,03], k-MR -0,06 [-0,12; +0,01], TSDm -0,08 [-0,14; -0,01] | Bảng V | [`results/meta/table4_rq1.csv`](../code/experiments/full_v1/results/meta/table4_rq1.csv) | [`paper_v3.py`](../code/experiments/full_v1/paper_v3.py) | Đã kiểm chứng |
| 5 | τ_b của từng cách đo trên từng hệ thống | Bảng VII | điểm của từng bộ test, sinh lại bằng seed cố định | [`make_suites.py`](../code/experiments/full_v1/make_suites.py), [`score_metrics.py`](../code/experiments/full_v1/score_metrics.py), [`meta_eval.py`](../code/experiments/full_v1/meta_eval.py) | Đã kiểm chứng |
| 6 | Trong từng hệ thống, 9/36 phép so sánh có ý nghĩa sau Holm | Bảng X | [`results/meta_v3/per_system_test.csv`](../code/experiments/full_v1/results/meta_v3/per_system_test.csv) | [`per_system_test.py`](../code/experiments/full_v1/per_system_test.py) | Đã kiểm chứng |
| 7 | Bỏ bất kỳ hệ thống nào, kết luận RQ1 không đổi | Mục V-A | [`results/meta_v3/rq1_leave_one_out.csv`](../code/experiments/full_v1/results/meta_v3/rq1_leave_one_out.csv) | [`paper_v3.py`](../code/experiments/full_v1/paper_v3.py) | Đã kiểm chứng |
| 8 | Với mutant tối thiểu, MC còn -0,01 [-0,09; +0,07] | Mục V-A | [`results/meta_v3/rq1_robustness.csv`](../code/experiments/full_v1/results/meta_v3/rq1_robustness.csv) | [`paper_v3.py`](../code/experiments/full_v1/paper_v3.py) | Đã kiểm chứng |
| 9 | RQ2: không cố định kích thước làm τ_b của độ phủ nhánh từ 0,13 lên 0,51, tức +0,38 [+0,32; +0,44] | Mục V-B | [`results/meta/size_control.csv`](../code/experiments/full_v1/results/meta/size_control.csv) | [`size_ci.py`](../code/experiments/full_v1/size_ci.py) | Đã kiểm chứng. Chỉ dùng seed 42 |
| 10 | RQ2: gộp tổ hợp MR đổi τ_b của MC +0,16 [-0,08; +0,39] và BCMD +0,26 [+0,06; +0,47] | Bảng IX | [`results_combo/meta/pooling_m1.csv`](../code/experiments/full_v1/results_combo/meta/pooling_m1.csv) | [`pooling_m1.py`](../code/experiments/full_v1/pooling_m1.py), [`paper_v3.py`](../code/experiments/full_v1/paper_v3.py) | Thăm dò. CI của MC chứa 0, CI của BCMD thì không, nhưng chưa hiệu chỉnh: Holm trên 19 mức thay đổi của RQ2 cho BCMD p = 0,32 (dòng 23) |
| 11 | RQ3: MC giúp ích ở 3 hệ thống và kém hơn ở 1 | Bảng X | [`results/meta_v3/rq3_identical.csv`](../code/experiments/full_v1/results/meta_v3/rq3_identical.csv) | [`paper_v3.py`](../code/experiments/full_v1/paper_v3.py) | Đã kiểm chứng |
| 12 | RQ3: BCMD không giúp ích ở hệ thống nào và kém hơn ở 3 | Bảng X | như trên | [`paper_v3.py`](../code/experiments/full_v1/paper_v3.py) | Đã kiểm chứng |
| 13 | RQ3: tỷ lệ cặp giống hệt và hai đặc điểm khác không dự báo được lợi thế | Bảng X; hai đặc điểm sau chỉ nêu ở Mục V-C | [`results/meta_v3/rq3_regression.csv`](../code/experiments/full_v1/results/meta_v3/rq3_regression.csv), [`rq3_moderators.csv`](../code/experiments/full_v1/results/meta_v3/rq3_moderators.csv) | [`paper_v3.py`](../code/experiments/full_v1/paper_v3.py) | Thăm dò |
| 14 | RQ1, kiểm tra thêm: với lỗi cài sẵn của SIR, chưa thấy cách đo nào hơn độ phủ nhánh | Bảng VIII | [`results/meta_v3/rq1_seeded.csv`](../code/experiments/full_v1/results/meta_v3/rq1_seeded.csv) | [`seeded_fault_check.py`](../code/experiments/full_v1/seeded_fault_check.py) | Thăm dò. Chỉ 61 lỗi phân biệt được các bộ test |
| 15 | 6.000 cặp SQLancer phát hiện 1/83 lỗi thật của SQLite | Mục V-A | [`results/SUMMARY.md`](../code/experiments/full_v1/results/SUMMARY.md) | [`real_fault_gt.py`](../code/experiments/full_v1/real_fault_gt.py) | Đã kiểm chứng số đếm. Quá ít lỗi để xếp hạng cách đo |
| 16 | Tỷ số odds của vùng vi sai 1,59 [0,65; 3,94] | Mục VI-A | [`tv2_v5/results/tables/`](../code/experiments/tv2_v5/results/tables/) | [`../tv2_v5/check_tables.py`](../code/experiments/tv2_v5/check_tables.py) | Thăm dò |
| 17 | Cần khoảng 133 hệ thống để kết luận về lợi thế trung bình 0,046 của MC, hoặc khoảng 28 với lợi thế 0,10 | Mục VI-B | [`results/meta_v3/rq1_primary.csv`](../code/experiments/full_v1/results/meta_v3/rq1_primary.csv) | [`paper_v3.py`](../code/experiments/full_v1/paper_v3.py) | Đã kiểm chứng. Tính theo xấp xỉ chuẩn |
| 18 | Chưa có công trình nào so nhiều tiêu chí MT trên cùng dữ liệu từng cặp với kích thước cố định | Mục II, Bảng I | [`references/literature_search_2026-12-20.csv`](../references/literature_search_2026-12-20.csv) | truy vấn ghi trong [`references/README.md`](../references/README.md) | Thăm dò. Tìm trên OpenAlex và arXiv, làm sau khi khẳng định đã được viết; 45/95 bài loại qua tiêu đề; 7 bài gần nhất đã đọc tóm tắt ngày 23/12. Ngày 24/12 tìm thêm trên IEEE Xplore và ACM DL: 7 bài mới, không bài nào đạt tiêu chí; chưa tìm trên Scopus |
| 19 | Trong 44.403 mutant có 230 mutant tương đương, không mutant nào bị kill | Mục VI-B | [`results/equivalent/equivalent_summary.csv`](../code/experiments/full_v1/results/equivalent/equivalent_summary.csv) | [`equivalent_commands.py`](../code/experiments/full_v1/equivalent_commands.py), [`equivalent_mutants.py`](../code/experiments/full_v1/equivalent_mutants.py), [`equivalent_summary.py`](../code/experiments/full_v1/equivalent_summary.py) | Đã kiểm chứng. Số mutant, số mutant được chạy tới và 2.295 mutant bị kill khớp với gói dữ liệu. 230 là cận dưới |
| 20 | Trên 8 và 6 hệ thống mà các cách đo cùng xác định, không nhãn nào của RQ1 đổi | Mục V-A | [`results/meta_v3/rq1_common_systems.csv`](../code/experiments/full_v1/results/meta_v3/rq1_common_systems.csv) | [`paper_v3.py`](../code/experiments/full_v1/paper_v3.py) | Đã kiểm chứng |
| 21 | Ở k = 100, τ_b trung bình của độ phủ nhánh với MS chỉ là 0,09 [0,05; 0,14]; của năm cách đo từ 0,01 (TSDm) đến 0,14 (MC) | Mục V-A, VI-A | [`table4_rq1.csv`](../code/experiments/full_v1/results/meta/table4_rq1.csv), [`review3_checks.csv`](../code/experiments/full_v1/results/meta_v3/review3_checks.csv) | [`review3_checks.py`](../code/experiments/full_v1/review3_checks.py) | Đã kiểm chứng |
| 22 | Một bộ test 100 cặp chỉ có trung bình 0,8 đến 6,0 input nguồn đi với từ hai MR và dưới 0,2 input với từ ba MR, nên kết luận về k-MR chỉ áp dụng cho bộ test rút cặp độc lập theo MR | Mục V-A, VI-B; báo cáo Bảng ở Mục 5.5 | [`kmr_source_overlap.csv`](../code/experiments/full_v1/results/meta_v3/kmr_source_overlap.csv) | [`kmr_source_overlap.py`](../code/experiments/full_v1/kmr_source_overlap.py) | Đã kiểm chứng trên 8 hệ thống có k-MR. Cần gói dữ liệu và tệp bộ test |
| 23 | RQ2, gộp tổ hợp MR: sau Holm trên 19 mức thay đổi, BCMD có p = 0,32 (p = 0,017 trước hiệu chỉnh) | Mục V-B | [`rq2_factors.csv`](../code/experiments/full_v1/results/meta_v3/rq2_factors.csv), [`review3_checks.csv`](../code/experiments/full_v1/results/meta_v3/review3_checks.csv) | [`review3_checks.py`](../code/experiments/full_v1/review3_checks.py) | Đã kiểm chứng. Kết quả gộp là thăm dò |
| 24 | Gộp bảy chương trình SIR thành một đơn vị: MC +0,09 [-0,05; +0,23], BCMD -0,04 [-0,13; +0,06], nhãn giữ nguyên | Mục VI-B | [`rq1_primary.csv`](../code/experiments/full_v1/results/meta_v3/rq1_primary.csv), [`review3_checks.csv`](../code/experiments/full_v1/results/meta_v3/review3_checks.csv) | [`review3_checks.py`](../code/experiments/full_v1/review3_checks.py) | Đã kiểm chứng. Chỉ còn 5 đơn vị |
| 25 | Kiểm tra chéo: MC_line hơn độ phủ dòng +0,18 [+0,07; +0,30], p = 0,005; Holm trên 17 cách đo 0,085, trên 9 cách đo đã công bố 0,048, trên họ bốn cách đo 0,021; trong từng MR còn +0,04 [-0,05; +0,14] | Mục V-A | [`tv2_v5/results/tables/RQ1_delta_pooled.csv`](../code/experiments/tv2_v5/results/tables/RQ1_delta_pooled.csv), [`review3_checks.csv`](../code/experiments/full_v1/results/meta_v3/review3_checks.csv) | [`../tv2_v5/check_tables.py`](../code/experiments/tv2_v5/check_tables.py), [`review3_checks.py`](../code/experiments/full_v1/review3_checks.py) | Thăm dò. Mốc so sánh là độ phủ dòng; ý nghĩa phụ thuộc họ phép thử |
| 26 | Ở k = 100, MS không dồn về 0: không bộ test nào dưới 0,1; trung vị 0,34 đến 0,84 trên mười hệ thống; riêng tot_info mọi bộ test trong 0,91 đến 1,00 với chín giá trị khác nhau | Mục VI-B | [`scores_main_k100.csv.gz`](../code/experiments/full_v1/results/scores_main_k100.csv.gz), [`review3_checks.csv`](../code/experiments/full_v1/results/meta_v3/review3_checks.csv) | [`review3_checks.py`](../code/experiments/full_v1/review3_checks.py) | Đã kiểm chứng |
| 27 | 9/36 kiểm định trong từng hệ thống có ý nghĩa sau Holm, tính lại được từ kho mã mà không cần tải Zenodo | Mục V-A, Bảng X | [`scores_main_k100.csv.gz`](../code/experiments/full_v1/results/scores_main_k100.csv.gz) | [`per_system_test.py`](../code/experiments/full_v1/per_system_test.py) | Đã kiểm chứng ngày 23/12: Δτ, CI và p trùng; bốn giá trị p sau Holm lệch ở chữ số thứ sáu |

## Chỗ lệch đã sửa: cặp SAE của Z3

Mục III và IV của bài viết rằng MS của Z3 không tính kill trên cặp SAE, nhưng script chấm điểm trước ngày 20/12 vẫn tính. Nhóm đã sửa mã (`GROUND_TRUTH_EXCLUDED_MRS` trong [`subject.py`](../code/mteval/core/subject.py)) và tính lại mọi bảng có dùng Z3.

| | Trước khi sửa (125 mutant) | Sau khi sửa (96 mutant) |
|:---|:---|:---|
| Δτ của MC trên Z3 | +0,01 | +0,01 |
| Δτ của BCMD trên Z3 | +0,16 | +0,04 |
| Δτ trung bình của BCMD, 11 hệ thống | -0,04 [-0,13; +0,05] | -0,05 [-0,13; +0,03] |
| Số phép so sánh có ý nghĩa trong từng hệ thống | 10/36 | 9/36 |
| Gộp tổ hợp MR, thay đổi τ_b của BCMD | +0,20 [-0,04; +0,43] | +0,26 [+0,06; +0,47] |

Kết luận RQ1 giữ nguyên. Ở RQ3, BCMD không còn giúp ích ở hệ thống nào. Ở RQ2, mức tăng của BCMD khi gộp tổ hợp MR có CI không chứa 0.

Phân tích đối chiếu trong [`tv2_v5/`](../code/experiments/tv2_v5/) cũng được tính lại. Có 1/102 phép so sánh với độ phủ dòng qua Holm: `C_diff_entropy`, một biến thể do nhóm tự đặt và không có trong bài (k = 100, p = 0,046).

## Những điểm thông báo yêu cầu rà soát

| Điểm | Hiện trạng |
|:---|:---|
| Cỡ mẫu và đơn vị độc lập | Đơn vị là hệ thống, n = 11 (k-MR 8, TSDm 6, TD 1). 300 bộ test trong một hệ thống không được coi là 300 quan sát độc lập khi kết luận chung. 7 chương trình SIR dùng MR từ cùng một bài, nên có thể không độc lập hoàn toàn. |
| Tách dữ liệu phát triển và kiểm tra | Không có mô hình nào được huấn luyện. Tuy nhiên, quy tắc kết luận được chốt sau khi có kết quả sơ bộ, và bài ghi rõ điều này. |
| Ground truth | Mutant, không phải lỗi thật. Kill độc lập với điểm của các cách đo. Có kiểm tra thêm với ba đáp án khác: giữ ô crash, mutant tối thiểu, lỗi cài sẵn SIR. |
| Timeout, lỗi và dữ liệu bị loại | Loại 2.488 cặp không hợp lệ, 68 mutant gây treo, hết bộ nhớ hoặc chạy quá 6 giờ, và 18.180 ô kill của SQLite không tái hiện được. Ô crash và timeout không được tính là kill. |
| CI, độ lớn hiệu ứng, độ phân giải | CI 95% theo t với Δτ trung bình. Kiểm định từng hệ thống dùng 10.000 lần bootstrap, p nhỏ nhất sau Holm là 0,0008 khi có bốn cách đo. |
| Số liệu thống nhất giữa các tài liệu | Số hệ thống, số cặp và số mutant khớp nhau giữa bài báo, README và `SUMMARY.md`. Số mutant bị kill khác nhau theo cách đếm: README và catalog tính cả ô crash (SQLite 960, DuckDB 940, Z3 125), bài báo thì không (732, 613, 96). |

## Chạy lại

```bash
cd code && pip install -e ".[dev]"
python experiments/tv2_v5/check_tables.py            # dòng 16, vài giây
cd experiments/full_v1
python size_ci.py                                    # dòng 9
python seeded_fault_check.py                         # dòng 14, dùng τ_b đã lưu
python paper_v3.py --paper ../../../paper/content    # dòng 4, 7, 8, 10 đến 13, 17; ghi lại các bảng của bài
git diff --stat -- ../../../paper/content            # bảng của bài phải giống hệt; CSV có thể lệch ở chữ số thứ 16
```

Dòng 5 cần chấm lại các bộ test từ gói Zenodo. Dòng 6 và phần gộp của dòng 10 nay tính lại được từ bản clone, nhờ điểm từng bộ test đã lưu trong kho (dòng 27; lệnh ở [`REPRODUCE.md`](../code/REPRODUCE.md) mục 2). Lệnh và thời gian chạy ở [`REPRODUCIBILITY.md`](../code/docs/REPRODUCIBILITY.md) và [README của full_v1](../code/experiments/full_v1/README.md).
