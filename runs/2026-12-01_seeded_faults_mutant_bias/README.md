# 2026-12-01: lỗi cài tay, lỗi thật và bias của mutant (Việt, Nhóm 1)

Việc tuần 30/11–06/12 trong `việc tuần này.txt`: (1) làm rõ lỗi cài tay, tìm thêm lỗi thật cho các bộ chưa có; (2) làm rõ cách cài mutant và xem nó có gây bias làm sai bước đánh giá không. Chạy trên intekcom ngày 01/12/2026, thư mục `~/IT5440/mteval_bias_2026-12-01`, image `python:3.12-slim` với venv có sẵn, không mạng, 4 nhân. Dữ liệu chỉ đọc: 6 gói SIR bản 1.1.1 tải từ Zenodo ngày 28/11 (`~/IT5440/mteval_repro/ref`), gói SQLite và DuckDB bản 1.0.2 trong `~/.cache/mteval/subjects` (thành viên khác tải). Thư viện `mteval` lấy từ nhánh main @4dc2086.

Báo cáo đầy đủ bằng tiếng Việt: `C:\IT5440\NewProject\Bao_cao_tuan_loi_cai_tay_mutant_01-12-2026.docx`.

## 1. Lỗi cài tay (6 gói SIR)

| Chương trình | Bản lỗi cài tay | MR phát hiện | Mutant | Mutant bị giết |
|---|---:|---:|---:|---:|
| tcas | 41 | 38 | 87 | 49 |
| tot_info | 23 | 11 | 221 | 89 |
| replace | 32 | 7 | 303 | 121 |
| schedule | 9 | 5 | 83 | 49 |
| schedule2 | 10 | 5 | 124 | 42 |
| print_tokens | 7 | 3 | 158 | 72 |
| **Tổng** | **122** | **69** | **976** | **422** |

Mull (`cxx_all`, mutant bậc 1) có tạo được thay đổi của bản lỗi không (đọc từng diff, `results/seeded/seeded_labels.csv`):

| Mức | Số bản | MR phát hiện |
|---|---:|---:|
| trùng khớp | 15 | 13 |
| tổ hợp nhiều mutant | 1 | 1 |
| cùng hiệu ứng | 2 | 1 |
| cùng loại, khác giá trị | 12 | 4 |
| Mull không có loại này | 92 | 50 |

## 2. Lỗi thật

- Gói SQLite có `realbugs.json`: 84 lỗi logic SQLite do SQLancer tìm (2019–2020); 83 chạy được, 73 tái hiện bằng test của báo cáo lỗi, **1 lỗi bị một cặp của gói phát hiện** (1 lượt phát hiện, 32885 lượt không chạy được trên bản cũ).
- Danh sách bug SQLancer, SQLite: 193 mục, 168 đã sửa, 84 lỗi logic đã sửa, theo năm {'2019': 159, '2020': 9}.
- Danh sách bug SQLancer, DuckDB: 75 mục, 72 đã sửa, 29 lỗi logic đã sửa, theo năm {'2020': 72}.
- Danh sách SQLancer tải về: https://raw.githubusercontent.com/sqlancer/bugs/master/bugs.json, tải lúc 2026-11-30T23:00:04Z, 375914 byte, SHA-256 a8f9782de51909ce89f0ff5ae5a80f65a073bc7e24ea1ec932d553bd280e6e53

## 3. Hồ sơ mutant

| Gói | Mutant (quần thể) | Bị giết | Tập kill khác nhau | Tối thiểu | Bị bao hàm | 2 toán tử lớn nhất | Không chạy tới | Phân biệt được (k=25) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| tcas | 87 (87) | 49 | 42 | 36 | 27% | 63% | 7 | 48 |
| tot_info | 221 (221) | 89 | 46 | 15 | 83% | 31% | 9 | 12 |
| replace | 303 (303) | 121 | 95 | 58 | 52% | 54% | 11 | 47 |
| schedule | 83 (83) | 49 | 41 | 22 | 55% | 40% | 0 | 30 |
| schedule2 | 124 (124) | 42 | 30 | 19 | 55% | 52% | 0 | 24 |
| print_tokens | 158 (158) | 72 | 64 | 34 | 53% | 65% | 9 | 39 |
| SQLite | 2000 (19361) | 118 | 109 | 54 | 54% | 37% | 1319 | 57 |
| DuckDB | 1995 (14363) | 125 | 109 | 39 | 69% | 30% | 1421 | 61 |

Toán tử theo gói: `results/profile/operators.csv`; độ khó từng mutant và lỗi cài tay: `results/profile/difficulty_<gói>.csv`.

## 4. Kết luận có đổi khi đổi đáp án không

Bộ test 25 cặp hợp lệ, seed 0 (cùng cách bốc với Nhóm 2). Cross: 500 bộ từ mọi cặp; within: 200 bộ trong mỗi MR, τ lấy trung bình theo MR. 11 thước đo tính bằng `mteval`; Kendall τ-b, bootstrap 1000 lần, Δτ so với C_stmt (ghép cặp).

Đối chiếu Nhóm 2 (báo cáo Q1–Q3, 29/11): 100 bộ đầu của thiết kế cross trùng các bộ của họ; τ của D_info, D_exec so với MS_mt khớp 7/7 số của báo cáo (`results/crosscheck_nhom2.json`).

**Thiết kế cross**

| Đáp án | τ với G1 (trung vị các gói) | Xếp hạng thước đo giống G1 (trung vị) | MC_line hơn C_stmt (số gói) |
|---|---:|---:|---|
| G1 MS_mt (mọi mutant) | 1 | 1 | 3 giữ · 3 ngược · 2 chưa rõ |
| G2 mutant tối thiểu | 0,67 | 0,93 | 2 giữ · 2 ngược · 4 chưa rõ |
| G3 bỏ mutant trùng | 0,94 | 0,96 | 3 giữ · 3 ngược · 2 chưa rõ |
| G4 phần lõi (ổn định, không timeout) | 0,97 | 1,00 | 2 giữ · 2 ngược · 2 chưa rõ · 2 không tính được |
| G5 chỉ cxx_default | 0,72 | 0,78 | 2 giữ · 2 ngược · 2 chưa rõ · 2 không tính được |
| G6 cân bằng toán tử | 0,73 | 0,78 | 3 giữ · 3 ngược · 2 chưa rõ |
| G7 kill chặt (bỏ ô crash) | 1,00 | 1,00 | 2 giữ · 3 ngược · 3 chưa rõ |
| G8 lỗi cài tay | 0,39 | 0,63 | 1 giữ · 2 ngược · 3 chưa rõ · 2 không tính được |

**Thiết kế within**

| Đáp án | τ với G1 (trung vị các gói) | Xếp hạng thước đo giống G1 (trung vị) | MC_line hơn C_stmt (số gói) |
|---|---:|---:|---|
| G1 MS_mt (mọi mutant) | 1 | 1 | 2 giữ · 2 ngược · 4 chưa rõ |
| G2 mutant tối thiểu | 0,74 | 0,91 | 2 giữ · 3 ngược · 3 chưa rõ |
| G3 bỏ mutant trùng | 0,96 | 0,95 | 2 giữ · 3 ngược · 3 chưa rõ |
| G4 phần lõi (ổn định, không timeout) | 0,98 | 1,00 | 3 giữ · 2 ngược · 1 chưa rõ · 2 không tính được |
| G5 chỉ cxx_default | 0,65 | 0,86 | 3 giữ · 2 ngược · 1 chưa rõ · 2 không tính được |
| G6 cân bằng toán tử | 0,74 | 0,91 | 2 giữ · 2 ngược · 4 chưa rõ |
| G7 kill chặt (bỏ ô crash) | 1,00 | 1,00 | 2 giữ · 3 ngược · 3 chưa rõ |
| G8 lỗi cài tay | 0,32 | 0,62 | 0 giữ · 1 ngược · 5 chưa rõ · 2 không tính được |

Δτ = τ(MC_line) − τ(C_stmt) theo gói (cross), [khoảng tin cậy 95%]:

| Gói | Đứng đầu với G1 | G1 | G2 | G6 | G8 |
|---|---|---|---|---|---|
| tcas | MC_branch | 0,39 [0,28; 0,49] | 0,36 [0,26; 0,46] | 0,19 [0,09; 0,29] | 0,25 [0,15; 0,36] |
| tot_info | C_branch | -0,39 [-0,49; -0,30] | -0,42 [-0,51; -0,33] | -0,34 [-0,42; -0,25] | -0,21 [-0,29; -0,12] |
| replace | D_info | 0,02 [-0,07; 0,11] | -0,02 [-0,11; 0,07] | 0,00 [-0,08; 0,09] | 0,04 [-0,06; 0,15] |
| schedule | mc_hit | 0,15 [0,07; 0,24] | 0,16 [0,07; 0,26] | 0,15 [0,07; 0,24] | 0,07 [-0,04; 0,16] |
| schedule2 | D_info | 0,01 [-0,08; 0,11] | 0,02 [-0,08; 0,11] | 0,03 [-0,06; 0,13] | -0,01 [-0,12; 0,10] |
| print_tokens | D_info | -0,21 [-0,27; -0,13] | -0,18 [-0,25; -0,10] | -0,17 [-0,24; -0,10] | -0,15 [-0,23; -0,07] |
| SQLite | MTcov | 0,10 [0,05; 0,15] | -0,02 [-0,07; 0,04] | 0,15 [0,10; 0,19] | — |
| DuckDB | D_exec | -0,08 [-0,14; -0,01] | -0,06 [-0,13; 0,01] | -0,08 [-0,14; -0,02] | — |

Đầy đủ (mọi thước đo, mọi đáp án, cả hai thiết kế): `results/sensitivity/sensitivity_long.csv`, `sens_<gói>.json`.

## 5. Sự cố trong lúc chạy

- Bản đầu của `gt_sensitivity.py` tạo lại bộ sinh số ngẫu nhiên cho mỗi bộ test của thiết kế cross (mọi bộ giống nhau); phát hiện khi chạy thử (mọi đáp án không đổi giữa các bộ), sửa trước khi chạy thật.
- Chỉ gói tcas có trường `cxx_default`; các gói SIR khác suy từ tên toán tử theo tài liệu Mull (cxx_default = increment + arithmetic + comparison + boundary). Trên tcas, cách suy khớp trường của gói ở mọi mutant. Lần chạy đầu của 5 gói SIR (chưa có G5) bị dừng và chạy lại; kết quả dùng là lần chạy lại.
- Phân loại tự động lỗi cài tay đọc nhầm chú thích `/* ... */` thành mã; sửa script để bỏ chú thích, rồi đọc lại từng diff để gán nhãn tay (`scripts/seeded_labels.py`).

## 6. Câu hỏi mở

- Nhóm có chọn phương án B (sinh cặp trên bản lỗi thật SQLite/DuckDB) không? Cần thời gian máy và người.
- Khi so SIR với DBMS (RQ2), Nhóm 2 có tính lại SIR chỉ với mutant cxx_default không?
- README của repo ghi gói SQLite không có dữ liệu lỗi thật, nhưng gói 1.0.2 có `realbugs.json`: nên sửa README.

## 7. Các file

| Thư mục | Nội dung |
|---|---|
| `scripts/` | `run_bias.sh` (chạy mọi bước trong image), `mutant_profile.py`, `seeded_diffs.py`, `seeded_labels.py`, `gt_sensitivity.py`, `crosscheck_nhom2.py`, `summarize_bias.py`, `show_sens.py`, `make_readme.py` |
| `results/profile/` | Hồ sơ mutant và lỗi cài tay từng gói |
| `results/seeded/` | Diff và nhãn của 122 bản lỗi cài tay |
| `results/sensitivity/` | Kết quả chấm lại theo 8 đáp án (json, csv, điểm từng bộ test .npz) |
| `results/summary.json` | Mọi con số mà README và báo cáo Word dùng |
| `logs/` | Log các lần chạy |
| `core/` | Danh sách phần lõi từ lần chạy lại ổn định 28/11 (`mutant_filter_<gói>.json`) |
| `SHA256SUMS` | Mã băm của mọi file |
