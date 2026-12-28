# Kiểm tra chéo 99 tệp điểm gốc (việc 3, M4–M5)

Người kiểm tra: Nguyễn Đình Quang Anh. Người tìm và đẩy dữ liệu: Dương Minh Đức. Ngày 28/12/2026.

## Lưu ý cho cả nhóm: chưa có gói công cụ V1.1 (28/12/2026)

- "V1.1" trong hướng dẫn của thầy là gói công cụ kiểm tra riêng (`START.cmd`, `expected_files.csv`), chỉ trùng số phiên bản với release của mã nguồn.
- Release `v1.1` và `v1.1.1` trên <https://github.com/mteval-bench/mteval> là bản phát hành mã nguồn khớp với bài báo, không có tệp đính kèm.
  Cây mã ở `v1.1.1` cũng không có `START.cmd` hay `expected_files.csv`.
- **Cần:** ai có gói công cụ (email của thầy hoặc nhóm trưởng Phương) gửi cho người chạy việc 2 và việc 3.
- Trước khi có gói này, mọi kiểm tra trong thư mục này không phải kết quả V1.1.

## Việc còn lại (28/12/2026)

| Việc | Trạng thái | Cần gì |
|---|---|---|
| Chạy công cụ V1.1 (tự kiểm tra, kiểm dữ liệu, đối chiếu `manifest.csv` với việc 2) | Chưa làm. **Việc 3 vì vậy chưa hoàn tất theo hướng dẫn** | Gói công cụ từ nhóm trưởng Phương hoặc thầy |
| Báo nhóm về gói V1.1 và cột `MTcov` | Cần làm | `MTcov` là cài đặt tạm, chưa đối chiếu được công thức với bài Liu và cộng sự; nói rõ với thầy trước khi dùng làm tiêu chí Liu |
| Pull request | Mở từ nhánh `anhndq262437m-crosscheck99` vào `main` | Review; PR gồm cả commit dữ liệu của Đức (nhánh `data/full-v1-scores`) |

## Danh sách MR (28/12/2026)

Đối chiếu với 11 gói công khai của Zenodo 10.5281/zenodo.24424157 (`mr_check.csv`):

| Kiểm tra | Kết quả |
|---|---|
| SHA-256 của gói so với `code/mteval/data/catalog.json` | 11/11 khớp |
| MR trong `mr_spec.json` trùng MR trong `pairs.json` | 11/11 |
| Cột `mrs` của 378 tệp máy chủ và 9 tệp Z3 sửa: đúng mọi tổ hợp m MR của gói, không có MR lạ | 387/387 tệp |
| M_s | 6 với duckdb, grep, sqlite; 3 với tám hệ thống còn lại |

Đối chiếu dùng `mr_spec.json` và `pairs.json`, không phải `mrs.csv` của công cụ V1.1. Phần này trùng việc 6, người phụ trách việc 6 có thể dùng lại.
Chạy lại: `python -I mr_check.py <thư mục 11 gói> <thư mục chứa scores và z3_scores_96> <catalog.json> <tệp ra>`.

## Cập nhật: đã có bản Z3 sửa đáp án

Sau lần kiểm đầu, thư mục chép từ Drive của nhóm có thêm `z3_scores_96/` (9 tệp, m = 3). Phần còn lại của thư mục giống hệt `scores/` trên git.

| Kiểm tra với 9 tệp Z3 sửa | Kết quả |
|---|---|
| 396 hệ số so với bản công bố | 396/396 |
| Toàn bộ τ_b đã công bố, theo seed và gộp seed | xem `z3_fixed/published_tau_summary.csv`; Z3 m = 3 và 10 hệ thống còn lại khớp hết |
| Khác bản máy chủ | 4 cột đáp án; `ED_weighted`, `ED_weighted_max` chỉ lệch nhiễu số thực (tối đa 1,2e-7), xem `z3_fixed/z3_fixed_vs_server.csv` |

9 tệp này được tính lại rồi thay cột, không phải đầu ra trực tiếp của một lần chạy (`../z3_scores_96/DOC_TRUOC.txt`).
Z3 với m = 1, 2 vẫn theo đáp án cũ. Chạy lại: `python -I full_tau.py <thư mục chứa scores và z3_scores_96> <results> <tệp ra>`,
`python -I z3diff.py <cùng thư mục> <tệp ra>`.

Phần dưới là kết quả lần kiểm đầu, trên tệp Z3 của máy chủ.

**Kết luận: đủ tệp, đọc được, nhưng chưa thể ghi PASS.** 36/396 hệ số của Z3 lệch so với bản công bố vì tệp Z3 còn giữ đáp án cũ.
Theo mục 03 của hướng dẫn V1.1, tình trạng này tương ứng REVIEW.

**Đây không phải kết quả của công cụ V1.1.** Tôi chưa có gói công cụ (START.cmd, expected_files.csv). Các kiểm tra dưới đây
do `crosscheck.py` thực hiện trên một bản sao riêng, lấy từ nhánh `data/full-v1-scores`.

## Kết quả

| Kiểm tra | Kết quả |
|---|---|
| Bản sao khớp `manifest.sha256` tính trên máy chủ | 778/778 tệp |
| Tệp chính (m = M_s), số dòng | 99/99 tệp, 9.900 dòng |
| `suite_id` 0–99, mỗi số một lần; `subject`, `seed`, `k`, `m` khớp đường dẫn | 99/99 |
| `C_branch`, `MTcov`, `MS_mt_rel_strict`, `MS_mt_min` hữu hạn, trong [0, 1], không hằng | 99/99 |
| Cột `mrs`: đủ m MR, giống nhau giữa các dòng và các tệp của một hệ thống | 11/11 hệ thống (`mr_sets.csv`) |
| Kendall τ_b cài đặt riêng so với scipy (sai số < 0,000001) | 396/396 |
| So với `results/meta/tau_all.csv` đã công bố (sai số < 0,000001) | 360/396 |
| k = 100 so với `results/scores_main_k100.csv.gz` | 10 hệ thống khớp mọi cột chung; Z3 lệch ở 4 cột đáp án |

## Sai lệch

Cả 36 hệ số lệch đều thuộc Z3 (9 tệp × 2 tiêu chí × 2 đáp án), sai số lớn nhất 0,247. Ví dụ seed 42, k = 100:

| Đáp án | Tiêu chí | τ_b từ tệp này | τ_b đã công bố |
|---|---|---|---|
| MS_mt_rel_strict | C_branch | 0,066 | −0,023 |
| MS_mt_rel_strict | MTcov | 0,110 | −0,005 |
| MS_mt_min | C_branch | 0,060 | 0,039 |
| MS_mt_min | MTcov | 0,060 | 0,023 |

Ở Z3, đáp án cũ làm đổi độ lớn, có trường hợp đổi cả dấu. Vì vậy **không dùng 9 tệp Z3 này để tính M4–M5**.

## Chưa làm được

- Chạy công cụ V1.1 và đối chiếu `manifest.csv` của tôi với bản của việc 2 (việc 2 chưa có `manifest.csv`).
- Đối chiếu cột `mrs` với `mrs.csv` của gói công cụ V1.1 (chưa có). Đã đối chiếu với gói Zenodo, xem mục "Danh sách MR".

## Cần nhóm trưởng quyết định

1. Gói gửi thầy dùng 9 tệp Z3 sửa (ghi rõ xuất xứ) hay tệp máy chủ kèm bản sửa riêng.
2. Theo hướng dẫn V1.1, `MTcov` là tiêu chí Liu, nhưng trong mã cột này là cài đặt tạm, chưa đối chiếu được công thức. Cần nói rõ với thầy.

## Chạy lại

```bash
# results/ lấy từ nhánh main, thư mục code/experiments/full_v1/results
python -I crosscheck.py <thư mục scores> <thư mục results> <thư mục ra>
```
