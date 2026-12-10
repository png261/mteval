# Công việc của Việt (vietnnq), Nhóm 1, giai đoạn MTEval (28/11–07/12/2026)

Thư mục này gom các tài liệu đã làm trong môn IT5440 sau khi thầy định hướng lại sang MTEval.
Kết quả chạy thực nghiệm (script, log, số liệu) nằm ở `runs/` của cùng nhánh này:

| Thư mục `runs/` | Nội dung |
|---|---|
| `2026-11-28_tcas_repro/` | Tạo lại gói tcas từ mã nguồn, so với gói Zenodo |
| `2026-11-28_totinfo_replace_repro/` | Tạo lại tot_info, replace, so với Zenodo |
| `2026-11-28_kill_stability/` | Chạy lại để đo độ ổn định của kết quả kill |
| `2026-11-28_schedule_schedule2_printtokens_repro/` | Tạo lại schedule, schedule2, print_tokens |
| `2026-12-01_seeded_faults_mutant_bias/` | Lỗi cài tay, lỗi thật và độ lệch (bias) của mutant |

## `bao_cao/`: báo cáo Word và slide

| File | Nội dung |
|---|---|
| `Bao_cao_tai_lap_tcas_2026-11-28.docx` | Tái lập tcas: các bước, kết quả so sánh, chỗ hướng dẫn chưa rõ |
| `Bao_cao_tai_lap_SIR_2026-11-28.docx` | Tái lập các chương trình SIR còn lại |
| `Tong_hop_ket_qua_28-11-2026.docx` | Tổng hợp kết quả cho buổi họp 29/11 |
| `Giai_thich_du_an_MTEval_29-11-2026.docx`, `..._01-12-2026.docx` | Giải thích dự án MTEval (bản 1 và bản 2) |
| `Bao_cao_tuan_loi_cai_tay_mutant_01-12-2026.docx` | Việc tuần: lỗi cài tay, cách cài mutant và bias |
| `Slide_hop_03-12-2026_Viet_loi_cai_tay_mutant.pptx` | Slide cho buổi họp 03/12 |
| `Bao_cao_tong_hop_cuoi_ky_IT5440_01-12-2026.docx` | Tổng hợp cuối kỳ |
| `Gop_y_Muc_III_MTEval_06-12-2026.docx` | Góp ý Mục III (bộ dữ liệu) của bài báo, mục G1–G17 |

## `paper_muc_III_06-12-2026/`: LaTeX Mục III đã sửa

Mã LaTeX của Mục III viết lại theo file góp ý, đặt theo cấu trúc `paper/draft/arxiv-short`.
Cách chép vào bài, biên dịch và các việc còn phải xác nhận: xem `README.txt` trong thư mục.

## `pdf/`

| File | Nội dung |
|---|---|
| `MTEval_main_sua_Muc_III_06-12-2026.pdf` | Cả bài, dùng Mục III mới |
| `MTEval_main_sua_Muc_III_06-12-2026_TO_VANG_CHO_SUA.pdf` | Bản mới, tô vàng chỗ đã sửa |
| `main_06-12-2026_GACH_DO_CHO_BO.pdf` | Bản 06/12 của nhóm, gạch đỏ chỗ bỏ đi |

## `scripts_tai_lieu/`: script dựng tài liệu

Các file Word/slide ở trên được dựng bằng các script Node.js này (`build_*.js`; số liệu đọc từ
`data_mteval.js` và các file kết quả trong `runs/`). `danh_dau_thay_doi_muc3.py` tạo hai bản PDF đánh dấu thay đổi.
Các script gọi `layout.js` theo đường dẫn tuyệt đối `C:/IT5440/Project/docs/word/layout.js` trên máy của Việt;
bản sao của file đó nằm ở `scripts_tai_lieu/layout.js`. Cài thư viện: `npm install` trong thư mục này.
