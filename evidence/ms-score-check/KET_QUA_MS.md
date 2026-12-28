# Kiểm tra hai cột mutation score chính và minimal

Người kiểm tra: Vũ Thị Hạnh Trang. Ngày: 28/12/2026.

## Kết luận

| Bộ tệp | Kết quả với `MS_mt_rel_strict` và `MS_mt_min` |
|---|---|
| 90 tệp gốc của 10 chương trình (trừ Z3), k = 25, 50, 100 | **PASS**, khớp giá trị tính lại |
| 9 tệp Z3 trong `z3_scores_96/` (bỏ cặp SAE) | **PASS**, khớp (sai lệch cỡ 1e-16, do làm tròn số thực) |
| 9 tệp Z3 gốc trong `scores/z3/` | **REVIEW: không dùng cho bài báo**, vì vẫn tính cả cặp SAE |

Bộ 99 tệp dùng được là 90 tệp trong `scores/` cộng 9 tệp trong `z3_scores_96/`.

## Vấn đề ở Z3

- `scores/z3/` tính cả các cặp của MR `sae`: 125 mutant giết được, 45 mutant tối thiểu. Đã tính lại theo cách này và khớp đúng cả 27 tệp (m = 1, 2, 3), nên đây là nguyên nhân của toàn bộ sai lệch.
- Cách đúng (bỏ `sae`): 96 mutant giết được, 37 mutant tối thiểu.
- `z3_scores_96/` chỉ có m = 3. Z3 với m = 1 và m = 2 hiện **chỉ có bản tính theo cách cũ**.
- README trong thư mục Drive đã ghi đúng vấn đề này.

## Đã kiểm gì

- Nguồn: thư mục Drive `MTEval_full_v1_scores` của nhóm, tải ngày 27–28/12/2026.
- SHA-256: 778/778 tệp trong `scores/` khớp `manifest.sha256`; 9/9 tệp Z3 đã sửa khớp `SHA256.txt`.
- Đủ 99 tệp chính (m lớn nhất), mỗi tệp 100 suite (`suite_id` 0..99). Hai cột hữu hạn, nằm trong [0, 1], không bị hằng theo từng chương trình.
- Tính lại độc lập từ 11 gói dữ liệu trên Zenodo (bản ghi 24424157, đã đối chiếu MD5): sinh lại suite bằng `make_suites.build` của kho png261/mteval (commit 28f039a), rồi tính điểm bằng mã viết riêng.
  - Strict kill: cặp vi phạm MR, không tính crash, timeout hay output_cap.
  - Chỉ dùng cặp có trạng thái `pass`; Z3 bỏ `sae`.
  - Tập tối thiểu (Ammann 2014) suy từ strict kill.
- Cả các tệp m nhỏ hơn của 10 chương trình ngoài Z3 cũng khớp.
- Ở k = 100, tệp gốc của 10 chương trình trùng với `scores_main_k100.csv.gz` đã công bố trong kho.

| Chương trình | m | Giết được (strict) | Tối thiểu |
|---|---:|---:|---:|
| tcas | 3 | 49 | 36 |
| totinfo | 3 | 89 | 15 |
| replace | 3 | 121 | 58 |
| schedule | 3 | 49 | 22 |
| schedule2 | 3 | 42 | 19 |
| print_tokens | 3 | 72 | 34 |
| print_tokens2 | 3 | 64 | 16 |
| grep | 6 | 368 | 53 |
| sqlite | 6 | 732 | 133 |
| duckdb | 6 | 613 | 88 |
| z3 (bỏ SAE) | 3 | 96 | 37 |

## Giới hạn

- Kết quả giết mutant lấy từ dữ liệu đã công bố. Không chạy lại mutant.
- Chỉ kiểm hai cột mutation score. Với `MTcov` chỉ xác nhận cột có mặt và hữu hạn trong 99 tệp của `scores/`, không kiểm giá trị. Không kiểm `C_branch` hay Kendall τ_b.
- Không sửa dữ liệu, mã nguồn hay bản công bố nào.

## Chạy lại

```
python -I compare_goc.py <kho>/code/experiments/full_v1 <gói dữ liệu> <thư mục scores>
python -I check_z3.py <thư mục kiemtra_ms> <kho>/code/experiments/full_v1 <gói dữ liệu> <thư mục MTEval_full_v1_scores>
```

`compare_goc.py` sẽ báo lỗi ở Z3 như đã giải thích ở trên. Cần numpy.
