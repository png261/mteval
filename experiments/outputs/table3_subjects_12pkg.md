# Bảng III: 12 hệ thống trong MTEval (12 gói v1, Zenodo draft 24424157)

Tính ngày 06/12/2026 trên 12 tarball có MD5 khớp `code/mteval/data/catalog.json` (Z3: bản đủ mutant, MD5 535a116f).

| Quy mô | Hệ thống | Thể loại | LOC | #MR | #Cặp sinh ra | #Cặp hợp lệ | #Mutant | #Bị kill |
|:---|:---|:---|---:|---:|---:|---:|---:|---:|
| Lớn | SQLite | DBMS | 152.866 | 6 | 6.000 | 6.000 | 2.000 | 88 |
| Lớn | DuckDB | DBMS | 152.908 | 6 | 6.000 | 5.990 | 1.995 | 82 |
| Lớn | Z3 | SMT solver | 507.768 | 3 | 3.000 | 2.138 | 6.628 | 96 |
| Lớn | CVC4 | SMT solver | 251.911 | 3 | 3.000 | 2.029 | 125 | 0 |
| Trung bình | grep | Xử lý văn bản | 10.072 | 6 | 3.000 | 3.000 | 1.586 | 368 |
| Nhỏ | replace | Xử lý văn bản | 512 | 3 | 3.007 | 2.997 | 303 | 121 |
| Nhỏ | print_tokens | Xử lý văn bản | 475 | 3 | 6.673 | 6.384 | 158 | 72 |
| Nhỏ | print_tokens2 | Xử lý văn bản | 401 | 3 | 6.651 | 6.067 | 157 | 64 |
| Nhỏ | schedule | Lập lịch | 292 | 3 | 6.033 | 5.551 | 83 | 49 |
| Nhỏ | schedule2 | Lập lịch | 297 | 3 | 6.176 | 5.936 | 124 | 42 |
| Nhỏ | tot_info | Tính toán số | 346 | 3 | 1.463 | 1.459 | 221 | 89 |
| Nhỏ | tcas | Logic điều khiển | 135 | 3 | 4.089 | 4.082 | 87 | 49 |
| **Tổng** | | | | 45 | 55.092 | 51.633 | 13.467 | 1.120 |

- #MR: `mr_spec.json`. #Cặp sinh ra: `pairs.json`. #Cặp hợp lệ: cặp có `status` = `pass` trong `clean.json`.
- #Mutant: số bản ghi trong `mutants_all.json`.
- #Bị kill: mutant có ít nhất một cặp hợp lệ trong `kills` mà không nằm trong `crashes`; ở Z3, CVC4 không tính cặp SAE (README gói: cặp SAE chỉ dùng cho độ phủ và MC). Tính cả cặp SAE thì Z3 = 125.
- LOC: đếm bằng một script kiểu cloc (bỏ dòng trống và dòng chỉ có chú thích; file .c/.h/.cc/.cpp/.hpp) trên mã nguồn đúng phiên bản dùng: SQLite `sqlite3.c` trong gói (commit 0450236c); DuckDB v0.5.1 `src/`; Z3, CVC4 `src/` trong ảnh Docker; SIR `source.alt`/`source.orig`; grep v5.
- Bản LaTeX của bảng: `table3_subjects_12pkg.tex`.
