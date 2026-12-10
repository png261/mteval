MỤC III (BỘ DỮ LIỆU MTEVAL), BẢN SỬA NGÀY 06/12/2026
=====================================================

Thư mục này chứa mã LaTeX của Mục III, đã sửa theo file góp ý Gop_y_Muc_III_MTEval_06-12-2026.docx
(các mục G1 đến G17). Bản PDF cả bài dùng Mục III mới: MTEval_main_sua_Muc_III_06-12-2026.pdf.

Các file đặt đúng vị trí như trong thư mục paper/draft/arxiv-short của nhánh main (03/12/2026).
Mã nguồn của bản PDF ngày 06/12 không có trong repo. Vì vậy Mục III được viết lại từ chữ trong PDF đó,
rồi đặt vào đúng các file của repo. Các mục khác của bài giữ nguyên như nhánh main. Phần chữ của các mục
này trùng với bản PDF 06/12; chỉ cách xếp trang và vị trí bảng, hình là khác.


1. CHÉP FILE VÀO REPO
---------------------
Thay file cùng tên:
  sections/03-benchmark.tex                       chỉ còn 5 lệnh \input (bỏ \phutrach như bản PDF 06/12)
  sections/03-benchmark/0-overview.tex            đoạn mở đầu, chèn Hình 1
  sections/03-benchmark/1-subjects.tex            III-A, chèn Bảng III
  sections/03-benchmark/3-mrs-and-pairs.tex       III-B
  sections/03-benchmark/5-mutants-and-kills.tex   III-C
  sections/03-benchmark/6-quality-and-format.tex  III-D
  tables/table2-subjects.tex                      Bảng III
  figures/fig1-overview.tex                       Hình 1, nay chèn file PDF thay cho mã TikZ

Thêm mới:
  figures/fig1-overview.pdf                       Hình 1 đã dựng sẵn (PDF vector)
  figures/fig1-overview-src.tex                   mã TikZ của Hình 1, chỉ cần khi muốn sửa hình

Xóa (không còn được gọi; nội dung đã gộp vào các file ở trên):
  sections/03-benchmark/2-construction.tex
  sections/03-benchmark/4-trace-collection.tex
  sections/03-benchmark/7-extensibility-license.tex

Tài liệu tham khảo: nối references_them.bib vào cuối references.bib (xem mục 3).


2. BIÊN DỊCH
------------
- Không cần sửa main.tex. Bảng III chỉ dùng các gói main.tex đã nạp (graphicx, booktabs, xcolor).
- Hình 1 là file PDF nên main.tex không cần gói tikz. Muốn sửa hình thì sửa figures/fig1-overview-src.tex,
  biên dịch riêng bằng xelatex hoặc tectonic (file dùng fontspec), rồi đổi tên PDF thành fig1-overview.pdf.
- Với \shownotestrue: số chưa xác nhận in màu đỏ và các TODO hiện ra.
  Với \shownotesfalse: số in màu đen và TODO biến mất.
- Bản PDF kèm theo được dựng bằng Tectonic 0.15 (XeTeX) trên Windows. Khi dựng, bản sao của main.tex phải
  ghi \input{sections/01-introduction.tex} (có đuôi .tex) vì cạnh file có thư mục cùng tên. Thay đổi này chỉ
  có trong bản sao để dựng; main.tex của repo không bị sửa. pdflatex trên Overleaf hay TeX Live không gặp
  lỗi này.


3. TÀI LIỆU THAM KHẢO
---------------------
Mục III trích ba tài liệu chưa có trong references.bib của nhánh main:
  do2005sir            SIR (Do, Elbaum, Rothermel 2005), là [33] trong bản PDF 06/12
  winterer2020yinyang  YinYang, semantic fusion (PLDI 2020), là [34]
  xie2013slice         Metamorphic slice (Inf. Softw. Technol. 2013), là [35]
Nếu bản LaTeX của nhóm đã có ba mục này dưới khóa khác thì đổi khóa trong 1-subjects.tex và
3-mrs-and-pairs.tex, không thêm trùng.


4. VIỆC CẦN LÀM TRƯỚC KHI NỘP
-----------------------------
- Chi xác nhận các số màu đỏ ở Bảng III theo subject_meta.json của gói trên Zenodo:
  Z3 (2.138 cặp, 2.000 mutant, 125 bị kill), CVC4 (2.000 mutant, 28 bị kill), grep (3.000 cặp, 368 bị kill),
  cả dòng print_tokens2, LOC của DuckDB và các ô tổng. Các TODO còn lại: công cụ đo LOC,
  print_tokens2 trong khoảng 92–100%, giấy phép của dữ liệu.
- Đầu mỗi file .tex có ghi chú (dòng bắt đầu bằng %): chỗ đã sửa, mục góp ý tương ứng và nguồn số liệu.
- Độ dài: khi in (không còn TODO), Mục III dài bằng bản PDF 06/12, khoảng 1,08 trang, tức vẫn vượt giới hạn
  1 trang. Cách rút gọn thêm: xem mục G17 của file góp ý.
- Các mục khác (Tóm tắt, Giới thiệu, Bảng I, Mục IV đến VII) vẫn viết theo 5 hệ thống. Danh sách câu
  cần sửa cho khớp nằm trong file góp ý (G1).
