# Kiểm tra chéo 99 tệp điểm gốc (việc 3, M4–M5)

Người kiểm tra: Nguyễn Đình Quang Anh. Người tìm và đẩy dữ liệu: Dương Minh Đức. Ngày 28/12/2026.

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
- Đối chiếu cột `mrs` với `mrs.csv` trong gói dữ liệu Zenodo (tôi không có gói trên máy này).
- Tìm điểm của lượt chạy lại 20/12/2026 (commit `d3ff6a9`), nguồn số Z3 trong bài báo.

## Cần nhóm trưởng quyết định

1. Tìm được bản 20/12 của Z3 (hỏi người chạy lượt đó), hoặc gửi thầy gói REVIEW kèm giải thích trên.
2. Không ghép Z3 của lượt khác vào bộ này khi chưa ghi rõ xuất xứ.

## Chạy lại

```bash
# results/ lấy từ nhánh main, thư mục code/experiments/full_v1/results
python -I crosscheck.py <thư mục scores> <thư mục results> <thư mục ra>
```
