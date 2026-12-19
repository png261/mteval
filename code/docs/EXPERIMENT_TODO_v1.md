# Danh sách cải thiện phần thực nghiệm MTEval (Nhóm 2, v1)

Ngày lập: 13/12/2026. Phạm vi: Mục IV (Khung đánh giá), Mục V (RQ1–RQ3), Bảng IV–V, Hình 3, Hình fig-pooled của `paper/draft/arxiv-short`. Dữ liệu đầu vào là 11 gói Zenodo v1.0 do Nhóm 1 phát hành; Nhóm 2 không sửa dữ liệu, chỉ sửa cách lấy mẫu, chấm điểm, suy luận và cách viết. Số liệu dẫn ở đây lấy từ `code/experiments/full_v1/results/SUMMARY.md`, `code/experiments/full_v1/common.py`, `code/mteval/inference/random_effects.py` và mã nguồn bài báo. Ước lượng tính bằng người-ngày; thời gian máy dựa trên lần chạy full_v1 (chấm điểm khoảng 5,8 giờ). Mục nào phụ thuộc việc của Nhóm 1 ghi rõ số mục trong `DATASET_TODO_v2.md`. Bản này đã cập nhật sau lần rà soát ngày 13/12/2026: số mục giữ nguyên để tham chiếu chéo không đổi; ưu tiên và nội dung một số mục thay đổi (xem tóm tắt).

## Tóm tắt việc cần làm

- **Làm đầu tiên:** mục 8. Nếu mutation score gần như không đổi giữa các bộ test thì τ ≈ 0,1 là do đáp án, và mục 6, 9, 11 phải đọc khác đi.
- **Phát hiện mới, sửa ngay:** quy tắc Holm trong từng gói không thể cho kết quả có ý nghĩa (p sau Holm luôn ≥ 0,08 vì B = 1000), nên kết luận chính của RQ1 hiện do thiết kế phép kiểm định (mục 6, Bảng E4).
- **Ba mục đổi kết luận của bài nhiều nhất:** mục 1 (phương sai khi gộp), mục 6 (phép kiểm định chính) và mục 8 (độ bão hoà).
- **Thứ tự trong P1:** mục 7 (power) trước mục 6, vì mục 7 cho biết nhãn "chưa kết luận" sẽ xuất hiện nhiều đến đâu.
- **Làm chung với Nhóm 1, mỗi việc một chủ:** Nhóm 2 chạy phân tích lỗi cài sẵn (mục 10), tính power và số chương trình cần có (mục 7), và viết lệnh tạo lại bảng, hình (mục 5). Nhóm 1 chỉ dùng lại kết quả. Bảng bàn giao và các mốc chung nằm ở phần "Liên kết giữa hai nhóm".
- **Tổng:** khoảng 23–28 người-ngày và 4–5 ngày máy.
- **Hình và bảng:** Hình E1–E7 và Bảng E1–E6 vẽ hoặc lấy từ `code/experiments/full_v1/results/` (lần chạy 08/12/2026); ô "?" là số cần tính. Nguồn TikZ của hình nằm trong `code/docs/figures/experiment_todo_v1/src/`.

| # | Việc | Ưu tiên | Người-ngày | Phụ thuộc |
|---|---|---|---|---|
| 1 | Sửa phương sai khi gộp τ; báo τ² và khoảng dự đoán | P0 | 2–3 | – |
| 2 | Thống nhất giao thức giữa hai phân tích và với văn bản | P0 | 1 | mục 6 |
| 3 | Xử lý cách đo trùng nhau và cách đo thiếu định nghĩa | P0 | 1 | – |
| 4 | Đưa bài về giới hạn trang; phân bổ kết quả trước | P0 | 1–2 | sau mục 1–3 |
| 5 | Sinh số liệu tự động, từ commit sạch | P0 | 2 | – |
| 8 | Kiểm tra phân phối mutation score và độ bão hoà | P0 | 2–3 | – |
| 6 | Δτ gộp kèm kiểm định tương đương; sửa giới hạn p của Holm | P1 | 2–3 | mục 1, 7 |
| 7 | Phân tích độ nhạy (power) với 11 hệ thống | P1 | 1–2 | mục 1 |
| 9 | Lợi thế của MC với mutant tối thiểu | P1 | 1,5 | Nhóm 1: mục 1, 6 |
| 10 | Đáp án thứ hai: lỗi cài sẵn của SIR | P1 | 2 | Nhóm 1: mục 11 (SQLite) |
| 11 | RQ3: các đặc trưng chưa kiểm tra | P1 | 2 | mục 8 |
| 12 | RQ2: chấm k-MR ở mọi m | P1 | 0,5 | – |
| 13 | Diễn giải độ lớn hiệu ứng | P2 | 1 | – |
| 14 | Phân tích theo từng MR | P2 | 1 | – |
| 15 | Chạy lại độ bền theo trạng thái ô | P2 | 1 | Nhóm 1: mục 1, 4, 5, 7 |
| 16 | Quyết định về MTcoverage | P2 | 0,5 | – |
| 17 | Đồng bộ bản tiếng Anh | P2 | 1 | mục 5 |

**Thay đổi so với bản trước:**

- Mục 8 lên P0; mục 7 lên P1 và làm trước mục 6.
- Mục 1 thêm τ² và khoảng dự đoán. Mục 4 thêm bước phân bổ kết quả. Mục 5 thêm yêu cầu commit sạch.
- Mục 6 thêm biện minh cho biên ±0,05 và chốt họ kiểm định Holm.
- Mục 8 nhận thêm việc tạo bộ test có chất lượng khác nhau (trước là DATASET_TODO mục 9), với điều kiện không chọn bộ test theo đáp án.
- Mục 10 ghi rõ số lỗi dùng được và hạ mức kỳ vọng.
- Mục 6 thêm lỗi cấu trúc của Holm trong từng gói (Bảng E4) và bước sửa.
- Thêm Hình E1–E7 và Bảng E1–E6.

## Liên kết giữa hai nhóm

Phần này giống nhau ở cả hai tài liệu. Ký hiệu: D là mục của `DATASET_TODO_v2` (Nhóm 1), E là mục của `EXPERIMENT_TODO_v1` (Nhóm 2).

**Nguyên tắc:**

- Mọi số trong paper được sinh từ một phiên bản dữ liệu (DOI ghi trong `provenance.txt`) và một commit code.
- Mỗi việc chung có một chủ, ghi ở bảng dưới; nhóm còn lại chỉ dùng kết quả.
- Dữ liệu được đóng băng một lần (mốc M2). Nhóm 2 chạy lại toàn bộ đúng một lần trên bản đó (khoảng 1 ngày máy), thay vì chạy lại sau mỗi thay đổi nhỏ.
- Sau M2, dữ liệu chỉ đổi bằng một phiên bản mới kèm đính chính (D22); khi đó Nhóm 2 chạy lại toàn bộ.

**Bàn giao:**

| Giao gì | Hướng | Dùng cho | Mốc |
|---|---|---|---|
| Phân phối mutation score và độ bão hoà theo gói (E8) | N2→N1 | quyết định có cần đổi pool hay cách sinh bộ test (D9) | M1 |
| Bảng độ rộng CI theo số chương trình (E7) | N2→N1 | chọn số chương trình mục tiêu (D17, D10, D11) | M1 |
| Catalog đã sửa, là nguồn số duy nhất (D2) | N1→N2 | Bảng III và macro số liệu (E5) | M1 |
| Trạng thái từng ô, `cell_status` (D1) | N1→N2 | định nghĩa kill và mẫu số MS (E2), độ bền (E15) | M1 |
| Tập mutant tối thiểu (D6) | N1→N2 | lợi thế của MC với mutant tối thiểu (E9) | M1 |
| Cờ `cxx_default` đủ trên SIR và grep (D4) | N1→N2 | chạy lại Bảng IV theo bộ toán tử (E15) | M2 |
| Tỷ lệ và danh sách ô flaky (D5) | N1→N2 | độ bền (E15) và phần mối đe doạ | M2 |
| Nhóm cặp trùng (D7) | N1→N2 | lấy mẫu tránh cặp trùng (E15), bootstrap theo cặp (E1) | M2 |
| Input gốc của từng cặp, `source_ids` (D8) | N1→N2 | chấm k-MR bậc 2 trên cả 11 gói (E12) | M2 |
| Độ ổn định của cặp test (D15) | N1→N2 | phần mối đe doạ | M2 |
| Lệnh `make paper-assets` (E5) | N2→N1 | người ngoài chạy lại, kiểm tra phát hành (D20, D21) | M2 |
| Số lỗi dùng được theo gói (E10) | N2→N1 | chọn lỗi thật cần thêm (D11, D14) | M2 |
| Lỗi thật của hệ thống lớn (D11) | N1→N2 | đáp án lỗi thật cho SQLite (E10) | v2 |

**Mốc đồng bộ:**

1. **M0 (hai ngày đầu): họp chốt năm quyết định chung.** (a) Định nghĩa kill thật và mẫu số của mutation score (D1, E2). (b) Tên file và cách tính tập mutant tối thiểu (D6, E9). (c) Bộ toán tử của kết quả chính (D4). (d) Catalog là nguồn số duy nhất, paper lấy số qua macro (D2, E5). (e) Phân bổ trang: Mục III tối đa 1 trang, Mục IV + V tối đa 1 trang, phần còn lại vào phụ lục hoặc repo (E4).
2. **M1 (cuối tuần 1): giao đợt một.** Nhóm 2 giao E8 và E7. Nhóm 1 giao D1, D2, D6 và gửi câu hỏi về giấy phép (D22). Trong tuần này Nhóm 2 làm các mục không cần dữ liệu mới (E1, E2, E3, E5) trên bản v1.0.
3. **M2 (cuối tuần 2): đóng băng dữ liệu.** Nhóm 1 phát hành một phiên bản Zenodo mới gồm D1, D4, D5, D6, D7, D8 và đã qua kiểm tra phát hành (D21). Nhóm 2 chạy lại toàn bộ một lần trên bản này (E9, E10, E12, E15) và sinh lại mọi bảng, hình bằng `make paper-assets`.
4. **M3 (tuần 3): hoàn thiện paper.** Hai nhóm viết chung phần mối đe doạ từ D5, D13, D15 và E8, E15. Một người ngoài nhóm chạy lại toàn bộ (D20). Cắt trang (E4) và đồng bộ bản tiếng Anh (E17).

![Hình E1: lịch làm việc chung của hai nhóm theo mốc M0–M3; mũi tên là các lần bàn giao.](figures/experiment_todo_v1/figE1_timeline.png)

**Việc nào trễ thì ảnh hưởng gì:**

- D1 hoặc D6 trễ: E9 và E15 chạy trên bản v1.0 và phải ghi rõ điều đó trong paper.
- E8 trễ: Nhóm 1 chưa biết có cần đổi pool hay không, và E6, E9, E11 chưa đọc được kết quả.
- D22 chưa có trả lời trước M2: phiên bản mới vẫn phát hành, datasheet ghi trạng thái đang chờ.

## P0: Sửa trước, rẻ, tránh claim sai

### 1. Sửa phương sai dùng khi gộp τ qua các hệ thống

- **Hiện trạng:** `dersimonian_laird_meta_analysis` (`mteval/inference/random_effects.py`, dòng 49–53) biến đổi Fisher z rồi dùng phương sai `1/(n−3)`, với `n` là số bộ test (300 mỗi gói). Công thức này là của hệ số Pearson, không phải Kendall τ. `n` cũng không phải cỡ mẫu thật: 300 bộ test lấy từ cùng một pool nên chồng cặp lên nhau, và nếu tăng `N_SUITES` thì CI hẹp lại dù dữ liệu không đổi.
- **Lý do:** CI 95% và I² ở Bảng IV, Hình fig-pooled, Mục V-A và V-C phụ thuộc trực tiếp vào phương sai này. Reviewer có nền thống kê sẽ hỏi ngay.

![Hình E2: τ gộp và CI 95% hiện tại của các cách đo chính (k = 100), kèm I². CI của nhóm vi sai rộng gần gấp đôi cov_line và I² 83–88%; cả hai con số sẽ đổi khi sửa phương sai.](figures/experiment_todo_v1/figE2_pooled_tau.png)

- **Các bước:**
  1. Ước lượng phương sai trong từng hệ thống bằng bootstrap hai tầng: lấy lại cặp của pool (theo MR), lấy lại bộ test, tính lại τ_b. Dùng phương sai bootstrap trên thang z (hoặc gộp trực tiếp τ, không đổi thang) làm trọng số DerSimonian–Laird.
  2. Dùng CI kiểu Hartung–Knapp–Sidik–Jonkman (đã có trong phân tích TV2, `inthout2014hksj`) cho cả Bảng IV, vì chỉ có 11 hệ thống.
  3. Kiểm tra độ nhạy: chạy với N = 100, 300, 1000 bộ test mỗi gói; CI gộp không được hẹp lại đáng kể khi N tăng.
  4. Sinh lại Bảng IV, fig-pooled, các số I² trong Mục V-A, V-C, Tóm tắt và Kết luận.
  5. Báo τ² và khoảng dự đoán (prediction interval) bên cạnh I². I² phụ thuộc phương sai trong từng gói, nên nó cũng đổi theo N nếu phương sai đó còn phụ thuộc N.
- **Nghiệm thu:** độ rộng CI gộp thay đổi < 10% giữa N = 300 và N = 1000; mọi số CI và I² trong bài khớp CSV mới; có unit test cho hàm phương sai mới. Bảng IV có τ² và khoảng dự đoán.
- **Ước lượng:** 2–3 người-ngày; khoảng 1 ngày máy.

### 2. Thống nhất giao thức giữa hai phân tích và với văn bản

- **Hiện trạng:**
  - Mục IV-B nói Cross-MR chia đều ⌊k/m⌋ ("không dùng Dirichlet"), còn đoạn kiểm tra chéo (Mục V-A) và `5-tv2-inference.tex` dùng Dirichlet và trỏ về Mục IV-B.
  - Mục IV-B và VI-B nói có k ∈ {25, 50, 100}, nhưng bài chỉ báo cáo k = 25 và 100 (k = 50 có trong `SUMMARY.md` mục 7).
  - Hai phân tích dùng mẫu số MS khác nhau (mutant bị pool kill so với mutant được chạy tới) và quy tắc kết luận khác nhau (Holm trong từng gói so với Holm trên Δτ gộp kèm biên ±0,05).
  - Quy tắc của RQ1 ở Mục I chỉ nói "Δτ có ý nghĩa sau Holm", không nói là trong từng gói hay gộp.
- **Lý do:** người đọc không biết kết quả nào là chính; các chỗ mâu thuẫn làm yếu toàn bộ Mục V.

**Bảng E1: các điểm khác nhau giữa hai phân tích (theo bài và code hiện tại).**

| Điểm | Phân tích chính (Bảng IV, `meta_eval.py`) | Kiểm tra chéo (TV2) |
|---|---|---|
| Chia k cặp cho các MR | chia đều ⌊k/m⌋ | Dirichlet(1, …, 1) |
| Mẫu số của MS | mutant bị pool kill (strict) | mutant được chạy tới |
| Cách gộp | DerSimonian–Laird trên τ, Fisher z, CI chuẩn | random effects trên Δτ, CI HKSJ |
| Quy tắc kết luận | Holm trong từng gói, Δτ > 0 | Holm trên Δτ gộp, kèm biên ±0,05 |

- **Các bước:** chọn **một** phân tích chính (xem mục 6), mô tả nó đầy đủ ở Mục IV; phân tích còn lại là kiểm tra độ bền, kèm một bảng nhỏ (hoặc chú thích) liệt kê đúng các điểm khác nhau. Báo cáo k = 50 hoặc bỏ k = 50 khỏi Mục IV-B và VI-B.
- **Nghiệm thu:** cùng một khái niệm (cách chia Cross-MR, mẫu số MS, quy tắc kết luận) chỉ có một mô tả trong bài; mọi \ref trỏ đúng chỗ.
- **Ước lượng:** 1 người-ngày.

### 3. Xử lý các cách đo trùng nhau và cách đo thiếu định nghĩa

- **Hiện trạng:**
  - Theo `SUMMARY.md` mục 7, SCMD và `MC_pairmean` có τ trùng khớp ở cả ba k (0,077 / 0,066 / 0,049); `C_pair` trùng `C_common`; `C_diff` trùng `MC_line`; `MTcov` trùng `MTcov_suite`. Mục 5b của SUMMARY đã liệt kê các cặp trùng, nhưng bài không nói. Cặp `MTcov`/`MTcov_suite` có số giống hệt nhưng chưa được đánh dấu ở cột `duplicate_of`.
  - Bảng III xếp khoảng cách CMD của Cao vào nhóm "Độ phủ vi sai", trong khi SCMD về bản chất là MC tính trung bình theo cặp. Như vậy nhóm 2 và nhóm 3 không thật sự độc lập.
  - SFMD và BFMD được định nghĩa ở Mục IV nhưng không có trong Bảng IV.
  - Bảng V có `C_pair`, `C_sub`, `C_diff_entropy`, `ED_cosine`, nhưng bài chính không định nghĩa chúng (`4-tv2-measures.tex` không được \input); bài chỉ nói chúng "được định nghĩa trong registry". Đây là các cách đo do nhóm tự đề xuất.

**Bảng E2: các cách đo trùng hoặc gần trùng (`SUMMARY.md` mục 5b).**

| Cặp | Loại | Hiện trạng trong `SUMMARY.md` |
|---|---|---|
| `MC_line` ≡ `C_diff` | trùng hệt | đã đánh dấu |
| `C_common` ≡ `C_pair` | trùng hệt | đã đánh dấu |
| `A_kMR1_*` ≡ `C_kMR1_*` (line, branch, func) | trùng hệt | đã đánh dấu |
| `MTcov` = `MTcov_suite` | số giống hệt | chưa đánh dấu |
| `SCMD` ≈ `MC_pairmean` | Spearman ≥ 0,995 ở mọi gói | liệt kê là gần trùng |
| `A_kMR2_*` ≈ `A_kMR3_*`; `C_kMR3_branch` ≈ `_func` ≈ `_line` | gần trùng | liệt kê là gần trùng |

- **Các bước:**
  1. Thêm một câu, hoặc một chú thích ở Bảng IV, nói rõ cặp nào trùng thứ hạng (SCMD ≡ MC trung bình theo cặp).
  2. Thêm SFMD/BFMD vào Bảng IV, hoặc nói rõ vì sao bỏ.
  3. Ở Bảng V, hoặc định nghĩa mỗi cách đo trong một dòng và đánh dấu "đề xuất của nhóm", hoặc bỏ các dòng đó.
  4. (Tuỳ chọn) Báo cáo τ giữa các cách đo với nhau (ma trận tương quan theo bộ test) để thấy nhóm nào chỉ là diễn đạt lại nhóm khác.
- **Nghiệm thu:** mọi tên cách đo xuất hiện trong bảng đều được định nghĩa trong bài hoặc được gắn nhãn rõ ràng; không có hai dòng nào trùng thứ hạng mà không ghi chú.
- **Ước lượng:** 1 người-ngày.

### 4. Đưa bài về đúng giới hạn trang

- **Hiện trạng:** `main.pdf` hiện dài 10 trang (bản có hiện ghi chú). README đặt giới hạn 4 trang trước tài liệu tham khảo, và Mục IV + V ≤ 1 trang kể cả bảng/hình. Riêng Mục IV + V đang có hai bảng toàn trang (Bảng IV và Hình 3) cộng Bảng V, Hình protocol và Hình pooled.
- **Làm trước (0,5 người-ngày, cùng lúc với mục 1–3):** lập bảng phân bổ cho kết quả của mục 6–14: cái nào vào bài chính, cái nào vào phụ lục hoặc repo. Mỗi mục đó thêm một câu, một cột hoặc một hình, trong khi Mục IV + V chỉ có 1 trang.
- **Các bước:** build với `\shownotesfalse` và đo số trang. Gộp Bảng IV với Bảng V, hoặc chuyển Bảng V và phân tích TV2 sang phụ lục hoặc repo. Giữ một hình chính (fig-pooled) và rút Hình 3 còn các gói đại diện. Chuyển chi tiết chi phí tính và kiểm tra cài đặt sang `REGISTRY.md`.

**Bảng E3: giới hạn trang theo `paper/draft/arxiv-short/README.md` (bản không ghi chú, tính cả bảng và hình).**

| Phần | Giới hạn | Phụ trách |
|---|---|---|
| Tóm tắt | 150–200 từ | chung |
| I. Giới thiệu | 0,7 trang | chung |
| II. Nền tảng | 0,7 trang | chung |
| III. Bộ dữ liệu | ≤ 1,0 trang | Nhóm 1 |
| IV. Khung đánh giá + V. Thực nghiệm | ≤ 1,0 trang | Nhóm 2 |
| VI. Thảo luận, mối đe doạ | 0,3 trang | chung |
| VII. Kết luận | 0,2 trang | chung |
| Tổng trước tài liệu tham khảo | 4 trang | |

- **Nghiệm thu:** bản không ghi chú có đúng 4 trang trước tài liệu tham khảo; CI `paper.yml` báo số trang đó. Mỗi kết quả của mục 6–14 có chỗ đặt đã ghi (bài chính, phụ lục hoặc repo).
- **Ước lượng:** 1–2 người-ngày (làm sau mục 1–3).

### 5. Sinh số liệu tự động, không gõ tay

- **Hiện trạng:** phần TV2 dùng macro sinh tự động (`tables/tv2-numbers.tex`), còn Bảng IV, fig-pooled và các số trong Mục V-A, V-B được chép tay từ `SUMMARY.md`. Lịch sử git cho thấy đã phải sửa 8 ô lệch do làm tròn hai lần. `common.py` mặc định `DATA_DIR = /home/intekcom/mteval_1/data_duc` (máy riêng). `SUMMARY.md` mục 1 cho thấy kết quả hiện tại được sinh khi cây làm việc còn file chưa commit.
- **Các bước:** viết `experiments/full_v1/make_paper_assets.py`, sinh `tables/table4-rq1.tex`, `figures/fig-pooled.tex` và `tables/full-v1-numbers.tex` (macro) từ `results/meta/*.csv`. Thay số trong văn bản bằng macro. Cho `DATA_DIR` mặc định trỏ tới cache của `mteval` sau khi tải từ Zenodo. Thêm một lệnh duy nhất chạy lại toàn bộ (`make paper-assets`). DATASET_TODO mục 20 gọi lại lệnh này, không viết lệnh thứ hai.
- **Nghiệm thu:** chạy lại script không tạo diff trong `paper/`; trong Mục V không còn số nào gõ tay; một người ngoài nhóm chạy được từ bản Zenodo mới tải. Kết quả được sinh từ một commit sạch, SHA ghi trong `provenance.txt`.
- **Ước lượng:** 2 người-ngày.

### 8. Kiểm tra phân phối của mutation score và độ bão hoà

- **Hiện trạng:** mọi τ_b gộp ở k = 100 đều dưới 0,2. Trên tcas, cov_line không đổi trên mọi bộ test. Bài giải thích bằng bão hoà, nhưng không cho thấy MS có biến thiên bao nhiêu giữa 300 bộ test, hay số giá trị khác nhau và tỉ lệ hoà.
- **Lý do:** nếu MS gần như không đổi giữa các bộ test, τ thấp có thể do đáp án, không do cách đo. Đây là câu hỏi đầu tiên reviewer sẽ đặt ra khi thấy τ ≈ 0,1. Kết quả mục này quyết định cách đọc mục 6, 9 và 11, nên làm đầu tiên.

![Hình E3: τ trung bình qua các gói theo k (`k_sensitivity.csv`). cov_line giảm gần một nửa khi k tăng từ 25 lên 100, còn MC_line tăng. Có thể đây là dấu hiệu cov_line bão hoà ở k lớn; bước 1 cần số liệu để xác nhận.](figures/experiment_todo_v1/figE3_tau_by_k.png)

- **Các bước:**
  1. Với mỗi gói và mỗi k, báo cáo độ lệch chuẩn của MS, số giá trị khác nhau, tỉ lệ cặp bộ test hoà về MS, và độ phủ trung vị.
  2. Thêm k nhỏ (ví dụ k = 10), hoặc chọn k theo từng gói sao cho MS trung vị không gần 1; vẽ τ theo k.
  3. Nêu kết quả trong một câu ở RQ2 hoặc phần mối đe doạ.
  4. Nếu MS gần như không đổi giữa các bộ test: tạo thêm bộ test có chất lượng khác nhau bằng cơ chế không dùng đáp án (đổi thành phần MR, đổi nguồn input, lấy mẫu cặp theo trọng số ngẫu nhiên). Không chọn bộ test theo mức MS: chọn theo chính đáp án làm τ tăng giả. Báo kết quả này riêng, không gộp vào Bảng IV. Việc này thay cho DATASET_TODO mục 9.

**Bảng E5: mẫu bảng cần điền ở bước 1 (11 gói × 3 giá trị k).**

| Gói | k | SD của MS | Số giá trị MS khác nhau | Tỉ lệ cặp bộ test hoà về MS | Độ phủ dòng trung vị |
|---|---|---|---|---|---|
| tcas | 25 / 50 / 100 | ? | ? | ? | ? |
| … | … | … | … | … | … |
| z3 | 25 / 50 / 100 | ? | ? | ? | ? |

- **Nghiệm thu:** có một bảng phụ (repo hoặc phụ lục) với các đại lượng trên cho 11 gói; Mục V giải thích được τ thấp là do đáp án hay do cách đo.
- **Ước lượng:** 2–3 người-ngày (kể cả bước 4); 0,5–1 ngày máy.

## P1: Kết luận đủ mạnh

### 6. Phép kiểm định chính cho RQ1: Δτ gộp kèm kiểm định tương đương

- **Hiện trạng:** kết luận chính, "không cách đo nào vượt cov_line có ý nghĩa", dựa trên Holm **trong từng gói** với 300 bộ test phụ thuộc nhau. Bài lại nói thêm rằng Δτ gộp của nhóm MC có CI không chứa 0 trước hiệu chỉnh, và MC cao hơn ở 7–8/10 gói. "Không có ý nghĩa" bị đọc như "tương đương", dù bài đã cố tránh cách đọc đó.
- **Lỗi cấu trúc (mới phát hiện):** p của Δτ trong từng gói được tính bằng bootstrap với B = 1000 (`N_BOOT` trong `common.py`), nên p nhỏ nhất có thể là 2/1001 ≈ 0,002. Holm hiệu chỉnh chung 40–52 cách đo mỗi gói, nên p sau Holm nhỏ nhất là 0,08–0,10 (Bảng E4). Như vậy quy tắc hiện tại **không thể** cho kết quả có ý nghĩa ở bất kỳ gói nào, kể cả khi CI bootstrap của Δτ nằm xa 0 (replace, grep, duckdb ở Hình E4). Câu "không cách đo nào vượt cov_line có ý nghĩa" vì vậy do thiết kế phép kiểm định, không do dữ liệu.

**Bảng E4: p nhỏ nhất trước và sau Holm, theo gói (`table4_rq1.csv`, k = 100).**

| Gói | Số cách đo trong họ Holm | p nhỏ nhất | p nhỏ nhất sau Holm |
|---|---|---|---|
| sqlite | 40 | 0,002 | 0,080 |
| duckdb | 40 | 0,002 | 0,080 |
| z3 | 40 | 0,002 | 0,080 |
| grep | 52 | 0,002 | 0,104 |
| replace | 50 | 0,002 | 0,100 |
| totinfo | 51 | 0,002 | 0,102 |
| schedule2 | 51 | 0,002 | 0,102 |
| print_tokens | 50 | 0,002 | 0,100 |
| tcas | 0 (cov_line không đổi) | – | – |


![Hình E4: Δτ của MC_line so với cov_line trong từng gói, kèm CI bootstrap 95% (`table4_rq1.csv`; tcas bỏ vì cov_line không đổi). Ba gói có CI nằm hẳn trên +0,05, một gói nằm hẳn dưới −0,05, nhưng không gói nào qua được Holm.](figures/experiment_todo_v1/figE4_delta_tau_per_subject.png)

- **Lý do:** với 11 hệ thống, câu hỏi đúng là "lợi thế gộp có khác 0 không" và "có nhỏ hơn một biên có nghĩa thực tế không". Kiểm định trong từng gói không trả lời được câu nào.
- **Lưu ý:** CI gộp của τ hiện có nửa độ rộng khoảng 0,08–0,10 ở các cách đo vi sai, với I² 80–88%. Vì vậy nhiều khả năng phần lớn cách đo sẽ nhận nhãn "chưa kết luận" với biên ±0,05 (đây là dự đoán, chưa chạy). Làm mục 7 trước để biết điều này và chọn cách viết.
- **Các bước:**
  1. Đặt Δτ gộp (random effects + HKSJ, phương sai theo mục 1) làm phép kiểm định chính, Holm trên các cách đo. Phân tích TV2 đã có sẵn khung này: dùng lại.
  2. Thêm kiểm định tương đương để phân biệt ba trường hợp: "tương đương", "hơn" và "chưa kết luận". Dùng lại quy tắc "CI nằm trong biên" đã có trong `experiments/analyze_tv2_rq1_rq2.py` (`EQ = 0.05`), không viết mới.
  3. Biện minh cho biên. Biên ±0,05 hiện chỉ là một hằng số trong code và bằng khoảng nửa độ lớn τ đang báo cáo. Viết một câu giải thích biên theo đơn vị dễ hiểu (xem mục 13), và báo thêm kết quả với một biên thứ hai (đề xuất: ±0,10).
  4. Sửa lỗi cấu trúc ở trên: phép kiểm định chính dùng p giải tích của Δτ gộp (không bị giới hạn bởi B). Nếu vẫn báo Holm trong từng gói như kiểm tra độ bền, tăng B lên ít nhất 20 000, để p nhỏ nhất sau Holm (khoảng 50 × 1/20 001 ≈ 0,0025) thấp hơn 0,05; hoặc thu họ Holm về bảy cách đo.
  5. Chốt họ kiểm định cho Holm: bảy cách đo của bài là họ chính. Các cách đo còn lại (`meta_eval.py` hiện hiệu chỉnh chung khoảng 60 cách đo trong từng gói) là phân tích khám phá, báo riêng.
  6. Viết lại quy tắc RQ1 ở Mục I và các câu kết luận (Tóm tắt, \rqanswer{1}, Kết luận) theo ba trường hợp đó.

![Hình E5: Quy tắc gán nhãn đề xuất cho mỗi cách đo, theo vị trí CI của Δτ gộp so với biên ±0,05.](figures/experiment_todo_v1/figE5_verdict_rule.png)

- **Nghiệm thu:** mỗi cách đo có đúng một nhãn (hơn / tương đương / kém / chưa kết luận), khớp giữa bảng, văn bản và tóm tắt. Biên tương đương có câu biện minh trong bài; họ kiểm định được ghi ở Mục IV. Với mọi họ kiểm định đang dùng, p nhỏ nhất đạt được sau Holm nhỏ hơn 0,05 (kiểm bằng một unit test).
- **Ước lượng:** 2–3 người-ngày; vài giờ máy (thêm vài giờ nếu tăng B).
- **Phụ thuộc:** mục 1 và mục 7 (làm trước).

### 7. Phân tích độ nhạy (power) với 11 hệ thống

- **Hiện trạng:** RQ1 và RQ3 kết luận "không có ý nghĩa" với 11 hệ thống (RQ3 chỉ có 1 gói tầng trung bình và 3 gói tầng lớn), nhưng bài không cho biết hiệu ứng nhỏ nhất mà thiết kế này phát hiện được.
- **Các bước:** với τ² ước lượng được, tính Δτ nhỏ nhất phát hiện được với power 80% (giải tích hoặc mô phỏng). Báo cáo một câu ở Mục V và ở phần mối đe doạ. Mô phỏng thêm với 15, 20 và 25 hệ thống để có bảng độ rộng CI theo số hệ thống. Nhóm 2 làm phần này một lần cho cả hai nhóm; Nhóm 1 dùng bảng đó để chọn số chương trình mục tiêu (DATASET_TODO mục 17).
- **Nghiệm thu:** bài có một câu dạng "với 11 hệ thống, thiết kế phát hiện được Δτ ≥ X với power 80%". Có bảng độ rộng CI theo số hệ thống (11, 15, 20, 25), đã gửi Nhóm 1.
- **Ước lượng:** 1–2 người-ngày.
- **Thứ tự:** làm trước mục 6.

### 9. Giải thích vì sao lợi thế của MC giảm một nửa với mutant tối thiểu

- **Hiện trạng:** với `MS_mt_min`, τ của MC_line giảm từ 0,14 xuống 0,07, còn cov_line giữ nguyên. Đây là kết quả quan trọng nhất về độ bền của RQ1, nhưng bài chỉ nêu trong một câu. Bài cũng không nói tập mutant tối thiểu được tính từ ma trận nào (strict hay không, có tính crash hay không).

![Hình E6: τ của các cách đo với đáp án chính và với mutant tối thiểu (`SUMMARY.md` mục 8). Nhóm vi sai mất khoảng một nửa τ, cov_line gần như không đổi.](figures/experiment_todo_v1/figE6_ground_truth_min.png)

- **Lý do:** nếu lợi thế của MC chủ yếu đến từ mutant dư thừa (subsumed), thì đó là lợi thế giả theo đúng cảnh báo của Papadakis và cộng sự (`papadakis2016threats`).
- **Các bước:** mô tả cách tính tập tối thiểu; báo cáo cỡ tập tối thiểu theo gói; tính Δτ (MC − cov_line) với `MS_mt_min` bằng phép kiểm định ở mục 6. Khi Nhóm 1 phát hành tập minimal mutant chính thức (DATASET_TODO mục 6) và `cell_status` (mục 1), chạy lại. Cân nhắc đặt `MS_mt_min` làm đáp án đồng chính.
- **Nghiệm thu:** Mục V có một đoạn ngắn, kèm số liệu, nói lợi thế của MC còn lại bao nhiêu khi bỏ mutant dư thừa.
- **Ước lượng:** 1,5 người-ngày; vài giờ máy.
- **Phụ thuộc:** Nhóm 1, mục 1 và 6.

### 10. Thêm đáp án thứ hai: lỗi cài sẵn của SIR (và lỗi thật SQLite nếu dùng được)

- **Hiện trạng:** Mục VI-B nói không dùng lỗi cài sẵn của SIR làm đáp án, nên "kết luận chỉ về mutant". Nhưng code đã có `experiments/run_tv2_seeded_faults.py` (chấm các cách đo theo tỉ lệ lỗi cài sẵn bị phát hiện) và `experiments/run_mutant_fault_coupling.py` (theo Andrews và cộng sự, ICSE 2005). `SUMMARY.md` mục 11 cũng đã có tương quan theo từng lỗi trên 7 gói SIR và SQLite. Tuy vậy số lỗi dùng được ít: theo bảng cuối mục 11, tcas có 35 lỗi có kết quả phát hiện thay đổi giữa các bộ test, sáu gói SIR còn lại mỗi gói 3–6 lỗi, SQLite 1 lỗi, grep 0.

![Hình E7: Số lỗi dùng được theo gói (`binary_outcome.csv`). Đáp án lỗi cài sẵn dựa chủ yếu vào tcas.](figures/experiment_todo_v1/figE7_usable_faults.png)

- **Lý do:** đây là cách rẻ để có một đáp án thứ hai, và kết quả gần như đã có sẵn. Đáp án này dựa chủ yếu vào tcas, nên nó chỉ giảm một phần mối đe doạ về tính hợp lệ cấu trúc; không viết như thể nó xoá được mối đe doạ đó.
- **Các bước:** chạy hai script trên với giao thức chính (sau mục 1–2); báo cáo τ của các cách đo với FD (fault detection) trên 7 gói SIR, và τ giữa hai thứ hạng cách đo (theo MS và theo FD). Nếu Nhóm 1 xác nhận lỗi thật SQLite bị phát hiện được (DATASET_TODO mục 11), thêm SQLite. Sửa lại Mục VI-B. Nhóm 2 chạy cả hai script; Nhóm 1 không chạy lại (DATASET_TODO mục 14).
- **Nghiệm thu:** Mục V có một câu hoặc một cột "đáp án lỗi cài sẵn (SIR)"; Mục VI-B không còn nói là không dùng. Bài ghi số lỗi dùng được của từng gói bên cạnh kết quả.
- **Ước lượng:** 2 người-ngày; dưới 1 ngày máy.
- **Phụ thuộc:** Nhóm 1, mục 11 (chỉ cho phần SQLite).

### 11. RQ3: kiểm tra các đặc trưng mà bài nói "chưa kiểm tra"

- **Hiện trạng:** Mục V-C viết rằng tỉ lệ cặp có hai bên chạy cùng các dòng, tỉ lệ mutant được chạy tới và tỉ lệ kill chỉ kèm crash "chưa được kiểm tra". Cả ba tính được ngay từ gói dữ liệu. Câu trả lời RQ3 hiện là một kết quả âm, gần như không cho người đọc điều gì để dùng.
- **Các bước:**
  1. Tính cho từng gói: tỉ lệ cặp có A_p = B_p, |A_p △ B_p| trung vị, tỉ lệ mutant được chạy tới, tỉ lệ kill chỉ kèm crash, độ biến thiên MS (mục 8) và OR Mantel–Haenszel của từng gói.
  2. Với 11 điểm, báo cáo Spearman giữa từng đặc trưng và Δτ(MC − cov_line), kèm CI bootstrap; nói rõ đây là phân tích khám phá, power thấp (mục 7).
  3. Một hình nhỏ (scatter Δτ theo tỉ lệ cặp giống nhau) nếu còn chỗ.

**Bảng E6: bảng cần điền ở bước 1.** Cột Δτ đã có từ `table4_rq1.csv` (k = 100); các cột còn lại tính từ gói dữ liệu.

| Gói | Tầng | Δτ (MC_line − cov_line) | Tỉ lệ cặp A_p = B_p | Tỉ lệ mutant được chạy tới | Tỉ lệ kill chỉ kèm crash | SD của MS (mục 8) |
|---|---|---|---|---|---|---|
| tcas | nhỏ | – (cov_line không đổi) | ? | ? | ? | ? |
| totinfo | nhỏ | -0,23 | ? | ? | ? | ? |
| replace | nhỏ | 0,45 | ? | ? | ? | ? |
| schedule | nhỏ | 0,06 | ? | ? | ? | ? |
| schedule2 | nhỏ | 0,09 | ? | ? | ? | ? |
| print_tokens | nhỏ | -0,01 | ? | ? | ? | ? |
| print_tokens2 | nhỏ | -0,04 | ? | ? | ? | ? |
| grep | trung bình | 0,22 | ? | ? | ? | ? |
| sqlite | lớn | 0,01 | ? | ? | ? | ? |
| duckdb | lớn | 0,20 | ? | ? | ? | ? |
| z3 | lớn | 0,03 | ? | ? | ? | ? |

- **Nghiệm thu:** câu trả lời RQ3 nêu được ít nhất một đặc trưng có liên hệ (hoặc nói rõ là không có, kèm CI).
- **Ước lượng:** 2 người-ngày.

### 12. RQ2: chấm k-MR ở mọi m

- **Hiện trạng:** chú thích Hình 3 ghi "k-MR mới chỉ được chấm ở m = M_s". Bảng III xếp k-MR vào nhóm "gắn với MR", tức nhóm mà câu hỏi RQ2 (số MR) liên quan trực tiếp nhất.
- **Các bước:** chấm `A_kMR1_branch` (và `A_kMR2_branch` trên 8 gói có định danh input nguồn) trên các bộ test của `results_combo`; vẽ lại Hình 3.
- **Nghiệm thu:** Hình 3 có đường đầy đủ cho k-MR; chú thích bỏ câu "mới chỉ".
- **Ước lượng:** 0,5 người-ngày; vài giờ máy.
- **Phụ thuộc:** Nhóm 1, mục 8 (`source_ids`) để chấm `A_kMR2_branch` trên cả 11 gói; trước đó chấm trên 8 gói.

## P2: Tăng giá trị cho người đọc

### 13. Diễn giải độ lớn hiệu ứng theo cách dễ hiểu

- **Hiện trạng:** bài chỉ báo τ_b (0,07–0,16), một con số khó hình dung.
- **Các bước:** đổi τ sang xác suất xếp đúng thứ tự (≈ (τ+1)/2 khi ít hoà, ví dụ τ = 0,16 tương ứng khoảng 58%). Thêm một tác vụ ra quyết định: chọn bộ test tốt nhất trong N bộ theo cách đo thì MS tăng bao nhiêu so với chọn ngẫu nhiên. TV2 đã có meta-metric quyết định (`table7-tv2-meta.tex`): lấy một dòng.
- **Nghiệm thu:** Mục V-A có một câu nói hiệu ứng theo đơn vị MS hoặc xác suất.
- **Ước lượng:** 1 người-ngày.

### 14. Phân tích theo từng MR

- **Hiện trạng:** RQ2 cho thấy gộp các MR sinh ra tương quan giả, nhưng không cho biết MR nào làm MC có ích và MR nào không.
- **Các bước:** từ các bộ test m = 1, báo cáo Δτ(MC − cov_line) theo từng MR trên 3 gói 6 MR; liên hệ với tỉ lệ cặp có A_p = B_p của MR đó.
- **Nghiệm thu:** có một câu ở RQ2 hoặc RQ3 nêu loại MR nào làm MC có ích.
- **Ước lượng:** 1 người-ngày.

### 15. Chạy lại độ bền theo trạng thái ô khi Nhóm 1 phát hành dữ liệu mới

- **Hiện trạng:** `MS_mt_rel_strict` phụ thuộc cách gộp crash/timeout (732 so với 735 trên SQLite). Các gói cũng dùng hai bộ toán tử mutant khác nhau.
- **Các bước:** khi có `cell_status` (DATASET_TODO mục 1), ô flaky (mục 5) và lọc cặp trùng (mục 7), chạy lại Bảng IV với 3 định nghĩa kill (strict, có timeout, có output_cap) với pool đã lọc cặp trùng, và với bộ toán tử `cxx_default` (DATASET_TODO mục 4); báo cáo độ lệch τ lớn nhất.
- **Nghiệm thu:** một câu trong phần mối đe doạ, kèm độ lệch τ lớn nhất.
- **Ước lượng:** 1 người-ngày; khoảng 1 ngày máy.
- **Phụ thuộc:** Nhóm 1, mục 1, 4, 5 và 7.

### 16. Quyết định về MTcoverage

- **Hiện trạng:** MTcoverage là dòng có τ cao nhất ở k = 25 (0,19), nhưng là định nghĩa của nhóm "phỏng theo" Liu 2024 và chưa đối chiếu với bài gốc (REGISTRY: UNVERIFIED).
- **Các bước:** lấy bài gốc qua thư viện trường hoặc liên hệ tác giả. Nếu đối chiếu được, đưa lại vào bảy cách đo; nếu không, đổi tên thành cách đo của nhóm (không gắn tên Liu) hoặc bỏ khỏi bảng.
- **Nghiệm thu:** REGISTRY và bài nói cùng một trạng thái cho cách đo này.
- **Ước lượng:** 0,5 người-ngày.

### 17. Đồng bộ bản tiếng Anh

- **Hiện trạng:** `arxiv-short-en` không có các file `*-tv2-*` và phải được sửa tay sau mỗi thay đổi số liệu.
- **Các bước:** sau mục 5, cho bản tiếng Anh dùng chung các file macro số liệu; kiểm tra mọi số trong Mục IV–V khớp giữa hai bản.
- **Nghiệm thu:** một script so khớp số giữa hai bản chạy trong CI và không báo lệch.
- **Ước lượng:** 1 người-ngày.

## Thứ tự gợi ý và tổng thời gian

1. Tuần 1: mục 8 trước tiên, rồi mục 1, 2, 3, 5 và bước phân bổ kết quả của mục 4 (sửa nền tảng, sinh lại toàn bộ số); sau đó mục 7 rồi mục 6.
2. Tuần 2: mục 9, 10, 11, 12, rồi phần cắt trang của mục 4 (cắt sau khi nội dung ổn định).
3. Khi Nhóm 1 giao dữ liệu mới: mục 15, và chạy lại mục 9, 10.
4. Còn thời gian: mục 13, 14, 16, 17.

Các mốc chung với Nhóm 1 (M0–M3) nằm ở phần "Liên kết giữa hai nhóm".

Tổng: khoảng 23–28 người-ngày và 4–5 ngày máy. Mục 1, 6 và 8 là ba mục làm thay đổi kết luận của bài nhiều nhất, nên ưu tiên chúng nếu thiếu người.
