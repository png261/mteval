# TODO: sửa theo góp ý lần 3 (bản cuối)

Nguồn: `GopY_NhomM5_MTEval.docx`, góp ý trên commit `b275989`.
**Hạn: 23h00 thứ Năm 24/12/2026.** Mọi việc ở mục A dùng dữ liệu sẵn có, không cần chạy lại mutant.
Số trang ghi theo PDF của bản nộp lần 3. Kiểm lại mọi con số bằng script của nhóm trước khi đưa vào bài.

## A. Bắt buộc (mục 2 của góp ý), theo thứ tự ưu tiên

### 1. Phạm vi kết luận về k-MR
- [x] Sinh lại các bộ kiểm thử bằng `code/experiments/full_v1/make_suites.py` (trong git chỉ có `results/suites/_summary.json`)
- [x] Đếm số đầu vào nguồn có ≥ 2 và ≥ 3 MR trong mỗi bộ, lập bảng cho tám hệ thống có k-MR
- [x] Nối bảng với tính chất ở mục 5.5 báo cáo (`report/*/chapters/05-framework/5-properties.tex`) và slide 13
- [x] Ghi giới hạn vào bài báo Mục V (`05-evaluation/1-rq1-effectiveness.tex`) và VI-B (`06-discussion/2-threats.tex`)
- [x] Ghi giới hạn vào báo cáo và slide 16
- [x] Thêm câu gợi ý của thầy ở RQ1 (tr. 8): "Our suites draw pairs independently per MR, so few source inputs occur with several MRs. This verdict applies to such suites only."

### 2. Kết quả kiểm tra chéo +0,18 trong bài báo
- [x] Thêm một đoạn vào bài: MC_line hơn cov_line +0,18 [+0,07; +0,30], p = 0,0053, Holm trên 17 cách đo 0,085, họ phép thử
- [x] Báo thêm Holm trên bốn cách đo đã công bố (khoảng 0,021, cần tính lại)
- [x] Nêu lý do không dựa vào nó: mốc là độ phủ dòng; trong từng MR lợi thế còn +0,04 [−0,05; +0,14]
- [x] Báo cáo tr. 87 (`report/vi/chapters/06-evaluation/6-cross-check.tex:57`): bỏ chữ "xác nhận", viết lại theo gợi ý của thầy (và bản `report/en`)

### 3. Đọc và trích Chen và cộng sự (ASE 2020)
- [x] Đọc `chen2020revisiting`, trích ở phần tổng quan (`02-background/4-related.tex`) và đe dọa tính hợp lệ
- [x] Trả lời từng luận điểm phản đối việc phân tầng theo cỡ bộ kiểm thử
- [x] Kiểm phân bố MS ở k = 100: có bị dồn về hai đầu không
- [x] Rà `zhang2019pseudo`: trích nếu liên quan, nếu không thì bỏ khỏi `references.bib`
- [x] Bài báo tr. 1 (`01-introduction/2-limitations.tex:9`): sửa "a known confounding variable" thành "often treated as a confounder [5], although this view is disputed [Chen et al., 2020]"

### 4. Khuyến nghị về độ phủ nhánh
- [x] Tính lại τ_b trung bình của độ phủ nhánh ở k = 100 (thầy ghi 0,09 [0,05; 0,14])
- [x] Phân biệt rõ ba con số: 0,13 (Kendall riêng phần), 0,12 (cỡ cố định), 0,09 (k = 100)
- [x] `06-discussion/1-guidelines.tex:14`: thay "Use branch coverage as the default" bằng câu gợi ý của thầy, lý do là chi phí thấp, có sẵn công cụ, chưa có cách đo nào hơn
- [x] `07-conclusion/1-summary.tex:5`: sửa "remains a sensible default" theo cùng ý
- [x] Báo cáo tr. 80 và slide 23–24: "Bắt đầu từ độ phủ nhánh vì rẻ; τ_b chỉ khoảng 0,09 khi cố định cỡ"

### 5. Hai số 133 và 28 hệ thống
- [x] Bài báo `06-discussion/2-threats.tex:13` và `07-conclusion/1-summary.tex:14`: "about 133 systems for the observed gain of 0.046, or about 28 for a gain of 0.10"
- [x] Slide 23: nêu cả hai số kèm δ

### 6. RQ2 và Holm
- [x] Tính p sau Holm của BCMD trên 19 phép so sánh (thầy ghi khoảng 0,32) và ghi vào bài
- [x] Gọi kết quả gộp MR là thăm dò
- [x] Tách ngưỡng độ lớn (ước lượng điểm trên 0,1) khỏi mức chắc chắn

### 7. Gộp SIR thành một đơn vị
- [x] Thêm phân tích coi bảy chương trình SIR là một đơn vị (thầy ghi MC khoảng +0,09 [−0,05; +0,23], cần tính lại)
- [x] Giới hạn phạm vi kết luận: TSDm chỉ có trên SIR; k-MR có trên SIR và grep

### 8. Điểm từng bộ kiểm thử trong kho
- [x] Đưa điểm k = 100, m = Ms (11 × 300 dòng) đã nén vào kho (lưu ý `.gitignore` đang chặn `*.npz` và `*.tar.gz`)
- [x] Viết một lệnh tính lại 9/36 kiểm định và phân tích gộp MR, ghi vào `code/REPRODUCE.md`
- [x] Thử từ bản clone mới, chưa tải Zenodo
- [x] Ghi rõ `results_combo` chưa được chạy lại từ cây mã sạch (đã có ở `REVIEW_RESPONSE.md`, thêm vào bài và báo cáo)

### 9. CONTRIBUTIONS.md
- [x] Mỗi người trong bảy người có ít nhất hai liên kết tệp hoặc commit kiểm được (hiện sáu người thiếu)
- [x] Ghi ai viết từng chương báo cáo, slide và phần dùng AI
- [x] Xác định số chương trình SIR dựng lại là năm hay sáu, rồi sửa cho khớp (`CONTRIBUTIONS.md:59` liệt kê sáu, `2-threats.tex:26` ghi năm)

### 10. Tag và nộp (làm cuối cùng, xem mục D)

## B. Câu chữ và số liệu (mục 3 của góp ý)

- [x] `CONTRIBUTIONS.md:49`: "Với mutant tối thiểu, MC đổi sang không tốt hơn, TSDm đổi sang kém hơn; các kết luận khác giữ nguyên"
- [x] `CONTRIBUTIONS.md:75`: Mục 6.5 → Mục 6.6
- [x] `references/novelty_matrix.md:26`: "CI của BCMD không chứa 0 (chưa hiệu chỉnh), của MC chứa 0"
- [x] `REVIEW_RESPONSE.md` mục 28: `report/main.pdf` → `report/vi/main.pdf`
- [x] Mã nhóm: sửa `KMHMT-05` thành `KHMT-05` trong `README.md`, `AGENTS.md`, `AI_USAGE.md`, `CONTRIBUTIONS.md`, `REVIEW_RESPONSE.md` (bìa báo cáo và slide đang ghi KHMT-05)
- [x] `README.md:29`: 0,13 là Kendall riêng phần; ở cỡ cố định là 0,12
- [x] `code/INSTALL.md:8`: ghi thêm Python 3.13.9 đã dùng để chạy lại
- [x] `report/vi/appendix/C-timeline.tex:19`: 23 tháng 12 → 24 tháng 12 (và bản `report/en`)
- [x] Báo cáo: thống nhất dấu thập phân (0,10 hay 0.10)
- [x] Báo cáo: thống nhất dấu phân nhóm (49.604 hay 49,604)
- [x] Báo cáo: chọn một cách dịch "seeded fault" (lỗi gieo hay lỗi cài sẵn)

## C. Bài báo tiếng Anh (mục 4 của góp ý)

- [x] Rút tóm tắt từ khoảng 320 từ còn 200–250 từ: vấn đề, dữ liệu, RQ1, một câu cho RQ2 và RQ3, giới hạn; bỏ phần liệt kê CI
- [x] Rút bản tóm tắt tiếng Việt cho khớp
- [x] Đưa phát hiện chính vào mở đầu và kết luận: mọi cách đo, kể cả độ phủ nhánh, tương quan thấp với điểm đột biến khi các bộ cùng cỡ
- [x] Nhật ký tìm kiếm: ghi rõ việc tìm làm sau khi viết khẳng định về tính mới; 45/95 bài mới sàng qua tiêu đề
- [x] Đọc bảy bài gần nhất chưa có tóm tắt
- [x] Rà giấy phép 12 PDF trong `references/`; bài nào không được chia sẻ thì thay bằng DOI (và cập nhật `AGENTS.md`) — nhóm quyết định gỡ cả 12 PDF khỏi bản hiện tại (23/12), chỉ giữ DOI trong `references/README.md`; PDF vẫn còn trong lịch sử git
- [ ] Không gửi arXiv, tạp chí hay hội nghị trước khi thống nhất với thầy

## D. Dựng lại và nộp

- [x] Dựng lại PDF bằng `tectonic main.tex`: các định dạng bài báo, báo cáo, slide
- [x] Chép slide sang `presentations/final_report.pdf`
- [x] Cập nhật `evidence/README.md`, `REVIEW_RESPONSE.md`, `CHANGELOG.md` cho các số mới
- [ ] Gộp mọi PR vào `main`
- [ ] Xem lại thông báo của thầy để lấy đúng tên tag (góp ý ghi `IT5440-FINAL-20261220`)
- [ ] Đặt tag có chú thích ghi `KHMT-05`, đẩy lên GitHub; không dời tag `IT5440-R3-20261220`
- [ ] Tạo zip bằng `git archive --format=zip -o mteval-final.zip <tên-tag>`
- [ ] Gửi thầy tên tag, mã commit và đường dẫn trước 23h ngày 24/12

## E. Trước buổi bảo vệ (mục 5 của góp ý)

- [ ] Mỗi thành viên mở tệp mình phụ trách, tính lại một con số tại chỗ, giải thích được cách rút bộ kiểm thử
- [ ] Chuẩn bị một bản chạy thử không cần mạng
- [ ] Tập trả lời: bao nhiêu đầu vào nguồn đi với hai MR trong bộ 100 cặp, ảnh hưởng gì tới k-MR?
- [ ] Tập trả lời: vì sao MC được +0,18 ở kiểm tra chéo và +0,05 ở phân tích chính?
- [ ] Tập trả lời: vì sao B = 1.000 cùng 46–122 phép thử không thể có ý nghĩa sau Holm?
- [ ] Tập trả lời: τ_b của độ phủ nhánh khoảng 0,09, khuyến nghị dựa trên lý do gì?
- [ ] Tập trả lời: nhóm đáp lại Chen và cộng sự thế nào?
- [ ] Tập trả lời: vì sao MC hơn ở replace nhưng kém ở tot_info?

## F. Sau học phần (mục 6 của góp ý, không thuộc hạn 24/12)

- [ ] Rút bộ kiểm thử theo đầu vào nguồn, mỗi đầu vào kèm mọi MR hợp lệ; tính lại k-MR và các cách đo khác
- [ ] So các cách đo ở cùng chi phí theo đề xuất của Chen và cộng sự
- [ ] Mở rộng sang hệ thống ngoài SIR (trình biên dịch, thư viện số học); khoảng 28 hệ thống cho ngưỡng 0,10
- [ ] Đăng ký trước quy tắc kết luận
- [x] Tìm bổ sung trên IEEE Xplore và ACM Digital Library (24/12: 22 và 25 kết quả, 7 bài mới, không bài nào đạt tiêu chí)
- [ ] Tìm bổ sung trên Scopus (nhóm chưa có quyền truy cập) hoặc Web of Science
