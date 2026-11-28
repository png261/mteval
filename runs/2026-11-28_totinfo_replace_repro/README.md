# Tái lập tot_info và replace từ đầu và so với gói trên Zenodo (28/11/2026)

Người chạy: Việt (nhóm 1). Cách làm như với tcas (`../2026-11-28_tcas_repro/`):
* Code: nhánh `fix/audit-22-11`, commit `9409244`.
* Máy: intekcom. Image: `dc_sqlite:latest`, tức image của bản phát hành.
* Mỗi chương trình chạy trên 1 nhân: tot_info nhân 14, replace nhân 15.

Không chạy lại trên image thứ hai, vì với tcas hai image đã cho kết quả giống hệt. Coverage vẫn được đối chiếu với
level B của Chi, vốn chạy trên image build độc lập. Gói mẫu là `mteval_totinfo_v1.tar.gz` và
`mteval_replace_v1.tar.gz` của bản nháp Zenodo 24424157 (bản 1.1.1, md5 khớp Zenodo).

## Kết luận

* **Cặp test, coverage, trạng thái hợp lệ: trùng từng byte với gói Zenodo** (`pairs.json`, `fu/`, `clean.json`,
  `elements.npz`, `elements_meta.json`). Coverage cũng khớp mã băm level B của Chi: 1.463 cặp tot_info, 3.007 cặp
  replace.
* **tot_info:**
  * Kill trùng ở 218/221 mutant, tức 247.292/247.295 ô (99,999%).
  * 23 bản lỗi SIR trùng từng byte.
  * 3 mutant lệch đã kiểm chứng được nguyên nhân (mục "Vì sao lệch").
* **replace:**
  * Kill trùng ở 247/303 mutant, tức 462.362/473.017 ô (97,75%).
  * 31/33 file bản lỗi trùng.
  * Phần lệch chủ yếu do **kết quả ngẫu nhiên**: cùng một ô, chạy 20 lần thì lúc crash (SIGABRT) lúc không. Bản lỗi
    v26 của SIR cũng vậy.
* **Gói Zenodo là bản 1.1.1**, giống tcas. Các trường `aborted_after_timeouts` của mutant và `kill_stability` không
  có code trong repo.
* **Thời gian trên 1 nhân:** tot_info 39 phút, replace 3 giờ 45 phút. replace lâu vì 41 mutant phải chờ đủ 50
  timeout, mỗi lần 2 giây.

## Kết quả

| Mục | tot_info | Gói Zenodo | replace | Gói Zenodo |
|---|---|---|---|---|
| Cặp test (MR1 / MR2 / MR3) | 1.463 (517 / 432 / 514) | trùng byte | 3.007 (1.308 / 1.149 / 550) | trùng byte |
| Cặp hợp lệ / không hợp lệ | 1.459 / 4 | trùng byte | 2.997 / 10 | trùng byte |
| Coverage (dòng / nhánh / hàm) | 125 / 88 / 7 | trùng byte | 255 / 180 / 21 | trùng byte |
| Mutant | 221 | 221 | 303 | 303 |
| Mutant bị giết | 88 | 89 | 124 | 121 |
| Mutant có crash | 19 | 20 | 64 | 56 |
| Mutant dừng sau 50 timeout | 2 | 0 | 41 | 43 |
| Ô kill | 81.157 | 82.769 | 34.141 | 34.384 |
| Bản lỗi SIR phát hiện được | 11/23 (cùng danh sách) | 11/23 | 7/32 (cùng danh sách) | 7/32 |
| `check_package.py`, `mteval dataset audit` | OK; 0 lỗi, 1 cảnh báo (G7) | giống | OK; 0 lỗi, 0 cảnh báo | giống |

Seed sinh cặp là `20261124`, mặc định của `sir_gen.py`, đúng như tài liệu ghi. Chương trình gốc dùng để sinh cặp được
build bằng `gcc -std=gnu89 -w -O0 -lm` (replace thêm `-D_POSIX_C_SOURCE=200112L`).

## Vì sao lệch

### tot_info: 3 mutant

| Mutant | Gói Zenodo | Chạy lại | Nguyên nhân (đã kiểm chứng, `logs/diag_totinfo_*`) |
|---|---|---|---|
| m177, dòng 83: `++i` → `--i` | 79 timeout, không bị dừng; 1.288 kill | dừng sau 50 timeout | Mỗi lần chạy mất 3,9–4,6 s trên intekcom, quá giới hạn 2 s; trên máy build thì xong trước 2 s. Gói Zenodo **không áp dụng** `MAX_TO=50` cho tot_info, dù `subject_meta.json` ghi 50 |
| m118, dòng 83: `<` → `>=` | 53 timeout, không bị dừng | dừng sau 50 timeout | Mỗi lần chạy mất 4,5–4,8 s, cùng lý do |
| m211, dòng 95: thay `InfoTbl(...)` bằng hằng số | giết 1.459 cặp | giết 1.456 cặp | Biến `infodf` không được gán, nên `df` in ra đổi mỗi lần chạy (21.865, 21.876, 21.895...). Quan hệ MR1 (`df` của b = 2 lần `df` của a) đôi khi tình cờ thỏa |

### replace

Kiểu lệch theo ô (`results/cell_agreement_replace.json`), xét các mutant không bị dừng sau 50 timeout ở lần chạy
nào:
* gói Zenodo `survived`, chạy lại `crash`: 9.099 ô;
* `killed` → `crash`: 737 ô;
* `survived` → `killed`: 433 ô;
* `killed` → `survived`: 190 ô;
* `crash` → `survived`: 133 ô.

Gần 10.000 ô lệch tập trung ở vài mutant: m281, m117, m264, m101, m289, m44, m50 (`results/` và
`logs/trans_by_mutant_replace.txt`).

Mình chạy lại 162 ô lệch, tối đa 3 ô cho mỗi mutant, trên cả 56 mutant lệch (`scripts/diag_cells.py`,
`results/diag_replace_cells.json`). Mỗi ô chạy 6 lần ghi stdout ra file có giới hạn 16 MB (cách hiện tại), và 6 lần
đọc stdout vào bộ nhớ (cách trước ngày 27/11):

| Phân loại | Số ô | Ý nghĩa |
|---|---|---|
| Chập chờn | 122 | Kết quả đổi giữa các lần chạy trên cùng máy |
| Phụ thuộc máy | 23 | 12/12 lần chạy trên intekcom ra cùng một kết quả, nhưng khác gói Zenodo |
| Giờ ra giống gói mẫu | 11 | Chạy lại thì ra đúng kết quả của gói Zenodo |
| Do giới hạn stdout 16 MB | 6 | Cách mới ra crash, cách cũ ra như gói Zenodo |

* **53/56 mutant lệch có ít nhất một ô chập chờn.**
* Chạy 20 lần: m281 cặp 10 crash 18/20 lần, m264 cặp 6 crash 13/20, m117 cặp 14 crash 17/20. Đổi cách ghi stdout
  thì tỉ lệ gần như không đổi.
* Crash là SIGABRT, output gần 0 MB (`logs/diag_replace_repeat.txt`, `logs/diag_replace_sizes.txt`). Nghĩa là
  mutant làm hỏng bộ nhớ, và glibc chỉ phát hiện tuỳ bố trí bộ nhớ của từng lần chạy.
* **Bản lỗi v26 của SIR cũng ngẫu nhiên:** cặp 99, 129, 271 bị giết 1–6/20 lần. Gói Zenodo có 4 ô kill, lần chạy lại
  có 38; số bản bị phát hiện (7/32) không đổi.
* Gói Zenodo tự ghi `kill_stability` của replace là 196/200. Mẫu 200 ô đó chưa thấy hết, vì ô ngẫu nhiên tập trung ở
  vài mutant.

## Hướng dẫn thiếu hoặc sai (bổ sung vào 10 điểm của tcas)

11. `pack_release.py` đọc kết quả `sir_pack.py` của replace từ `~/chi/mteval_release/replace_build`, của tot_info từ
    `~/sir_build/release/totinfo`. README không ghi.
12. tot_info: gói Zenodo không áp dụng `MAX_TO=50` (m177: 79 timeout mà không bị dừng), nhưng `subject_meta.json`
    ghi `max_timeouts_per_mutant: 50`.
13. `deviations` của tot_info và replace để trống. Trong khi đó README của `factory/release_v1` ghi hai chương trình này
    chạy bằng runner cũ (stdout đọc vào bộ nhớ, không giới hạn).
14. Kết quả timeout phụ thuộc tốc độ máy (`T_SIDE` = 2 s), nhưng gói không ghi máy hay CPU đã chạy.
15. Mẫu `kill_stability` (200 ô, nửa bị giết, nửa không) không phát hiện được các ô ngẫu nhiên tập trung ở vài mutant.

## Đề xuất

* Chạy mỗi ô kill ít nhất 3–5 lần rồi đánh dấu ô không ổn định (hoặc ghi tỉ lệ crash), thay vì một lần chạy cộng mẫu
  200 ô.
* Ghi CPU và tải máy vào `subject_meta.json`. Ghi đúng `MAX_TO` đã dùng cho từng chương trình.
* Khi chấm độ đo, nên dùng kill không tính crash (`kills` trừ `crashes`, audit có sẵn `kill_matrix_strict`) và loại
  các mutant có ô ngẫu nhiên. Có thể lọc mutant có hành vi không xác định bằng ASan hoặc Valgrind.

## Lệnh đã chạy

```bash
# scripts/run_sir_level.sh L1 <prog> dc_sqlite:latest <cpu>: sinh cặp, rồi build list cov clean kill (cờ như run_sir_prog.sh), faults (như run_faults.sh)
docker run ... -v $H/sir_build:/w -v $X/$P:/sir:ro -v $X/$P/inputs:/inputs:ro dc_sqlite:latest bash -c \
  "cp /sir/source.alt/source.orig/*.[ch] . && gcc -std=gnu89 -w -O0 $x *.c -o orig.exe -lm && python3 /w/scripts/sir_gen.py $P /sir/testplans.alt/universe /inputs orig.exe /w/pairs/${P}_xie"
docker run ... -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS="$x" -e MULL_CFG=/w/scripts/mull_all.yml \
  -v $H/sir_build:/w -v $X/$P/source.alt/source.orig:/src:ro -v $X/$P/inputs:/inputs:ro dc_sqlite:latest /w/scripts/sir_pipeline.py <phase> /w/pairs/${P}_xie
# scripts/pack_sir.sh L1 <prog>: sir_pack.py -> pack_release.py -> to_schema_v1.py trong image evalpy
# so sánh: ../2026-11-28_tcas_repro/scripts/compare_packages.py, scripts/kill_diff.py, scripts/cell_agreement.py
```

## Các file

| File | Nội dung |
|---|---|
| `results/summary_<prog>.json` | số liệu tổng hợp (đọc từ file kết quả của pipeline) |
| `results/cmp_ref_vs_<prog>.json`, `kill_diff_<prog>.json`, `cell_agreement_<prog>.json` | so từng file, từng mutant, từng ô với gói Zenodo |
| `results/diag_replace_cells.json` | 162 ô lệch của replace chạy lại 6 + 6 lần, kèm phân loại |
| `results/mteval_audit_<prog>_{ref,new}.json` | audit của gói Zenodo và gói tạo lại |
| `results/reference_zenodo_checksums.txt` | md5, sha256 của hai gói Zenodo |
| `logs/` | log pipeline và đóng gói; `diag_*`: các lần chạy lại để tìm nguyên nhân |
| `scripts/` | script tạo lại, đóng gói, so sánh và chẩn đoán |
| `SHA256SUMS` | `sha256sum -c SHA256SUMS` (các file trong thư mục này, trừ README) |

Gói tạo lại nằm trên intekcom: `~/IT5440/mteval_repro/pkg/L1/{totinfo,replace}/final/`. Gói không đưa vào git vì
`.gitignore` chặn `*.tar.gz`.

## Câu hỏi thêm cho Chi

6. tot_info chạy với `MAX_TO` bao nhiêu? tot_info và replace có chạy bằng runner trước ngày 27/11 không?
7. Với các ô kill ngẫu nhiên (replace, tot_info m211): chạy lại nhiều lần để đánh dấu, hay giữ nguyên và ghi vào
   `limitations`?
