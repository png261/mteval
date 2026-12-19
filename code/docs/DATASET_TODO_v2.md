# Kế hoạch cải thiện dataset MTEval (v2)

Ngày lập: 13/12/2026. Tài liệu liệt kê 22 việc cần làm để nâng chất lượng bộ dữ liệu trước khi nộp paper. Mỗi việc có: **yêu cầu** (cần làm gì), hiện trạng, lý do, các bước, kết quả, và tiêu chí nghiệm thu (khi nào coi là xong). Ngưỡng ghi "đề xuất" cần nhóm thống nhất trước khi làm. Tài liệu [1]–[28] lấy từ `references.bib` của paper; từ [29] trở đi chưa được đối chiếu. Bản này đã cập nhật sau lần rà soát ngày 13/12/2026: số mục giữ nguyên để tham chiếu chéo không đổi; ưu tiên và phạm vi một số mục thay đổi (xem tóm tắt).

## Tóm tắt việc cần làm

- **Làm ngay (P0):** mục 1, 2 và 22. Mục 22 phải gửi câu hỏi về quyền phát hành trong tuần đầu, vì dữ liệu SIR đã nằm trên Zenodo và việc chờ trả lời có thể mất 1–3 tuần.
- **Trước khi nộp paper (P0–P2):** khoảng 20–30 người-ngày. Phần còn lại (P3–P4, khoảng 54–82 người-ngày) dành cho v2 và được ghi trong paper là hạn chế.
- **Việc đổi được kết quả của paper:** mục 1 (trạng thái từng ô), mục 5 (ô kill không ổn định) và mục 6 (tập mutant tối thiểu). Mục 2, 21, 22 không đổi kết quả nhưng tránh bị bắt lỗi.
- **Hình và bảng:** Hình 1 là lịch chung; Hình 2–8 giữ từ bản trước (đánh số lại). Bảng 1–4 lấy từ `catalog.json` và `SUMMARY.md`; ô "?" là số cần tính. Nguồn TikZ của Hình 1 nằm trong `code/docs/figures/dataset_todo_v2/src/`.
- **Làm chung với Nhóm 2, mỗi việc một chủ:** mục 9, 14 và 17 do Nhóm 2 thực hiện (EXPERIMENT_TODO mục 8, 10, 7); mục 20 gọi lại lệnh của Nhóm 2 (EXPERIMENT_TODO mục 5). Bảng bàn giao và các mốc chung nằm ở phần "Liên kết giữa hai nhóm".

| # | Việc | Ưu tiên | Người-ngày | Thay đổi so với bản trước |
|---|---|---|---|---|
| 1 | Lưu rõ kết quả của từng lần chạy cặp test trên mutant | P0 | 3–4 | – |
| 2 | Sửa các con số sai trong catalog | P0 | 1 | sửa 84 thành 83 |
| 22 | Kiểm tra giấy phép và quy trình sửa lỗi dữ liệu | P0 | 1–2 | từ P4 lên P0 |
| 4 | Tính thêm kết quả trên bộ mutant chung | P1 | 1–2 | thành phân tích độ nhạy |
| 5 | Chạy lại một mẫu ô kill thật | P1 | 2–3 | đổi đối tượng: ô kill thật thay cho ô crash/timeout |
| 6 | Phát hành tập mutant tối thiểu | P1 | 0,5–1 | TCE để sang v2 |
| 21 | Tự động kiểm tra trước mỗi lần phát hành | P1 | 2–3 | từ P4 lên P1 |
| 3 | Ghi phiên bản code của 34 lỗi thật (Defect4MR) | P2 | 4–6 | từ P0 xuống P2 |
| 7 | Đánh dấu các cặp test trùng nhau | P2 | 2–3 | sửa phần hiện trạng |
| 8 | Lưu input gốc của từng cặp test | P2 | 2–3 | đặc trưng input để sang v2 |
| 15 | Kiểm tra các cặp test có chạy ổn định không | P2 | 1–2 | từ P4 lên P2 |
| 9 | Tạo bộ test có chất lượng khác nhau | Nhóm 2 | – | chuyển sang EXPERIMENT_TODO mục 8 |
| 14 | Chứng minh mutant đại diện được cho lỗi thật | Nhóm 2 | 0,5 | Nhóm 2 chạy (mục 10 của họ) |
| 17 | Tính xem cần bao nhiêu chương trình | Nhóm 2 | 0,5 | Nhóm 2 tính (mục 7 của họ) |
| 10 | Thêm chương trình cỡ trung bình | P3 | 10–16 | kiểm tra cỡ của ứng viên |
| 11 | Thêm lỗi thật cho các hệ thống lớn | P3 | 8–12 | thêm bước tìm nguyên nhân; đặt lại ngưỡng |
| 12 | Ghi lại cách sinh bộ test của hệ thống lớn | P3 | 3–4 | – |
| 13 | Kiểm tra bằng tay các kết quả kill không ổn định | P4 | 3–4 | thu hẹp về 3 hệ thống lớn |
| 16 | Đo lại coverage bằng một công cụ khác | P4 | 3–4 | – |
| 18 | Thêm chương trình viết bằng ngôn ngữ khác C/C++ | P4 | 15–25 | ghi là hạn chế trong paper |
| 19 | Lưu thời gian chạy | P4 | 2–3 | – |
| 20 | Cho người ngoài nhóm chạy lại toàn bộ | P4 | 3–5 | gọi lại lệnh của Nhóm 2 |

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

![Hình 1: lịch làm việc chung của hai nhóm theo mốc M0–M3; mũi tên là các lần bàn giao.](figures/dataset_todo_v2/fig0_timeline.png)

**Việc nào trễ thì ảnh hưởng gì:**

- D1 hoặc D6 trễ: E9 và E15 chạy trên bản v1.0 và phải ghi rõ điều đó trong paper.
- E8 trễ: Nhóm 1 chưa biết có cần đổi pool hay không, và E6, E9, E11 chưa đọc được kết quả.
- D22 chưa có trả lời trước M2: phiên bản mới vẫn phát hành, datasheet ghi trạng thái đang chờ.

## Thuật ngữ

- **Chương trình (subject):** phần mềm được dùng làm đối tượng thử, ví dụ sqlite, grep, tcas.
- **MR (metamorphic relation):** quy tắc "nếu đổi input theo cách X thì output phải đổi theo cách Y".
- **Cặp test:** một input gốc và một input sinh ra từ nó theo MR; chạy cả hai rồi kiểm tra MR có đúng không.
- **Mutant:** bản sao chương trình bị sửa một chỗ nhỏ để giả lập lỗi.
- **Kill:** một cặp test làm MR bị vi phạm trên mutant, tức là phát hiện được "lỗi giả" đó. "Kill thật" (kill strict) là kill không do crash hay timeout.
- **Mutation score (MS):** tỷ lệ mutant bị kill; dùng làm thước đo chất lượng bộ test.
- **Bộ test (suite):** một tập cặp test được chọn ra để đánh giá.
- **Metric:** cách đo độ đầy đủ của bộ test (ví dụ coverage); benchmark đánh giá xem metric nào dự đoán tốt mutation score.
- **τ (Kendall):** mức tương quan thứ hạng, từ −1 đến 1; càng gần 1 thì metric càng dự đoán đúng.
- **Gói (package):** dữ liệu của một chương trình, phát hành trên Zenodo.
- **Người-ngày:** công của một người trong một ngày làm việc.

## P0: Sửa trước, rẻ, tránh claim sai

### 1. Lưu rõ kết quả của từng lần chạy cặp test trên mutant

**Yêu cầu:** Với mỗi cặp test chạy trên mỗi mutant, lưu đúng một kết quả trong 5 loại: không vi phạm, vi phạm MR, crash, timeout, output quá 16 MB.

**Thời gian:** 3–4 người-ngày; máy: ~1 ngày. **Đọc thêm:** [[1]](#ref-1), [[19]](#ref-19), [[16]](#ref-16)

![Hình 2: trạng thái mỗi ô hiện nay và đề xuất.](figures/dataset_todo_v2/fig1_cell_states.png)

- **Hiện trạng:** Kết quả hiện được lưu thành 3 danh sách chồng lên nhau (`kills`, `crashes`, `timedout`). Khi nạp vào mteval, các danh sách này còn lại 2 bảng 0/1, nên crash, timeout và "output quá 16 MB" bị gộp làm một.
- **Lý do:** Vì gộp như vậy, cùng một dữ liệu nhưng đếm số mutant bị kill thật ra hai con số khác nhau (732 và 735).

**Các bước:**

1. Thêm trường `cell_status` với 5 giá trị trên vào định dạng gói (`PACKAGE_SCHEMA_v1.md`).
2. Đọc log có sẵn trên build server để gán kết quả cho từng ô; riêng duckdb, chạy lại các ô kết thúc vì hết bộ nhớ (exit 137).
3. Sửa script đóng gói (`to_schema_v1.py`) và bộ nạp của mteval để dùng trường mới.

**Kết quả:** Người dùng tự chọn cách tính "kill thật"; con số 732/735 hết mâu thuẫn.

**Nhóm 2 dùng ở:** EXPERIMENT_TODO mục 2 (định nghĩa kill và mẫu số), mục 9 và mục 15.

**Nghiệm thu (đạt khi):**

- Cả 11 gói có `cell_status`; lệnh kiểm tra gói (`mteval dataset audit`) báo 0 lỗi.
- Số mutant bị kill thật khớp bảng trong `SUMMARY.md` ở mọi subject; chênh lệch 732/735 được giải thích bằng văn bản.
- Hai bảng 0/1 dựng từ trường mới giống hệt bảng cũ.

### 2. Sửa các con số sai trong catalog

**Yêu cầu:** Làm cho mọi con số trong `catalog.json` khớp với dữ liệu thật trong từng gói.

**Thời gian:** 1 người-ngày; máy: –. **Đọc thêm:** [[29]](#ref-29), [[26]](#ref-26)

- **Hiện trạng:** `catalog.json` (danh mục các gói dữ liệu) ghi sqlite có 0 lỗi thật, trong khi gói sqlite có 83 lỗi dùng được theo `SUMMARY.md` (bản trước của tài liệu này ghi 84; cần đối chiếu lại với `realbugs.json`); số của z3 và grep cũng lệch với bảng kết quả. Catalog còn khoảng 50 mục chưa phát hành mang số giả, và vẫn liệt kê cvc4 dù đã bị rút.
- **Lý do:** Reviewer sẽ so con số trong paper với dữ liệu; số sai làm mất uy tín cả bộ dữ liệu.

**Bảng 1: số lỗi trong `catalog.json` so với `SUMMARY.md` mục 2.** Catalog dùng một trường `num_real_defects` cho cả lỗi thật và lỗi cài sẵn, và dùng không nhất quán.

| Gói | Catalog (`num_real_defects`) | `SUMMARY.md` | Vấn đề |
|---|---|---|---|
| sqlite | 0 | 83 lỗi thật | thiếu lỗi thật |
| z3 | 1 | 0 | ghi thừa |
| grep | không ghi | 1 lỗi thật | thiếu trường |
| tcas | 0 | 41 lỗi cài sẵn | không tính lỗi cài sẵn |
| replace | 0 | 32 lỗi cài sẵn | không tính lỗi cài sẵn |
| totinfo | 0 | 23 lỗi cài sẵn | không tính lỗi cài sẵn |
| schedule | 9 | 9 lỗi cài sẵn | tính lỗi cài sẵn là lỗi thật |
| print_tokens | 7 | 7 lỗi cài sẵn | tính lỗi cài sẵn là lỗi thật |
| schedule2, print_tokens2 | không ghi | 10 lỗi cài sẵn mỗi gói | thiếu trường |
| cvc4 | 1, vẫn liệt kê | đã rút | cần đánh dấu `withdrawn` |


**Các bước:**

1. Viết script tự lấy số từ file `subject_meta.json` của từng gói để ghi vào catalog.
2. Tách hai trường `num_real_defects` và `num_seeded_faults`. Đánh dấu các mục chưa phát hành là `planned`, cvc4 là `withdrawn`.
3. Thêm bước tự kiểm tra catalog vào CI.

**Kết quả:** Catalog trở thành nguồn số duy nhất cho paper.

**Nghiệm thu (đạt khi):**

- 0 chỗ lệch giữa catalog và 11 gói; không còn số giả.
- Số lỗi thật giống nhau ở catalog, datasheet, `SUMMARY.md` và paper.

### 22. Kiểm tra giấy phép và quy trình sửa lỗi dữ liệu

**Yêu cầu:** Xác nhận được phép phát hành dữ liệu sinh ra từ chương trình SIR, và ghi quy trình sửa lỗi sau phát hành.

**Thời gian:** 1–2 người-ngày; máy: – (có thể chờ phản hồi 1–3 tuần). **Đọc thêm:** [[29]](#ref-29), [[6]](#ref-6)

- **Hiện trạng:** Chương trình SIR không được phân phối lại, nhưng dữ liệu coverage và kill sinh ra từ chúng đang được phát hành. Chưa có quy trình đính chính khi phát hiện lỗi.
- **Lý do:** Có thể bị hỏi về quyền phát hành dữ liệu. Dữ liệu SIR đã nằm trên Zenodo và việc hỏi quyền có thể mất 1–3 tuần, nên bắt đầu ngay.

**Các bước:**

1. Đọc điều khoản của SIR và grep (GPL-2.0); hỏi bên giữ quyền nếu cần.
2. Ghi kết luận vào datasheet và README.
3. Thêm quy trình đính chính (erratum).

**Kết quả:** Không vướng vấn đề pháp lý.

**Nghiệm thu (đạt khi):**

- Có văn bản xác nhận quyền phát hành.
- Datasheet có mục giấy phép và quy trình đính chính.

## P1: Ground truth đáng tin hơn

### 4. Dùng cùng một bộ mutant cho mọi chương trình

**Yêu cầu:** Tính thêm kết quả trên một bộ toán tử mutant chung (`cxx_default`) như một phân tích độ nhạy, bên cạnh kết quả chính.

**Thời gian:** 1–2 người-ngày; máy: ~6 giờ. **Đọc thêm:** [[10]](#ref-10), [[15]](#ref-15), [[16]](#ref-16), [[21]](#ref-21)

![Hình 3: bộ toán tử Mull theo nhóm subject.](figures/dataset_todo_v2/fig2_mutant_ops.png)

- **Hiện trạng:** Ba hệ thống lớn dùng bộ toán tử `cxx_default` của Mull; 7 chương trình SIR và grep dùng bộ lớn hơn `cxx_all`. Gói SIR và grep đã có cờ cho biết mutant nào thuộc `cxx_default`.
- **Lý do:** Kết quả gộp đang trộn hai bộ toán tử. τ được tính trong từng chương trình, nên đây là một nguồn khác biệt giữa các chương trình chứ không làm τ sai; cần đo xem nó đổi thứ hạng metric bao nhiêu.

**Các bước:**

1. Tính thêm mutation score chỉ trên mutant có cờ `cxx_default`.
2. Nhóm 2 chạy lại bước tính kết quả (`meta_eval.py`) trong EXPERIMENT_TODO mục 15; giữ kết quả với `cxx_all` để so sánh.
3. Báo số mutant còn lại của từng chương trình SIR sau khi lọc (tcas hiện chỉ có 87 mutant); nếu còn quá ít thì ghi rõ.

**Bảng 2: mutant theo gói hiện nay (`SUMMARY.md` mục 2).** Cột cuối điền sau bước 1.

| Gói | Bộ toán tử | Mutant đã chạy | Bị kill | Kill thật | Còn lại với `cxx_default` |
|---|---|---|---|---|---|
| tcas | `cxx_all` | 87 | 49 | 49 | ? |
| totinfo | `cxx_all` | 221 | 89 | 89 | ? |
| replace | `cxx_all` | 303 | 121 | 121 | ? |
| schedule | `cxx_all` | 83 | 49 | 49 | ? |
| schedule2 | `cxx_all` | 124 | 42 | 42 | ? |
| print_tokens | `cxx_all` | 158 | 72 | 72 | ? |
| print_tokens2 | `cxx_all` | 157 | 64 | 64 | ? |
| grep | `cxx_all` | 2.986 | 368 | 368 | ? |
| sqlite | `cxx_default` | 19.328 | 960 | 732 | không đổi |
| duckdb | `cxx_default` | 14.328 | 940 | 613 | không đổi |
| z3 | `cxx_default` | 6.628 | 125 | 125 | không đổi |


**Kết quả:** Biết kết quả gộp có phụ thuộc bộ toán tử hay không.

**Nghiệm thu (đạt khi):**

- Mọi mutant của SIR và grep có cờ `cxx_default`.
- Có bản Table IV tính với `cxx_default` (phụ lục hoặc repo); bản chính ghi bộ toán tử đã dùng.
- Có bảng cho thấy thứ hạng metric có đổi khi đổi bộ toán tử hay không.

### 5. Chạy lại một mẫu ô kill thật để đo tỷ lệ kết quả không ổn định

**Yêu cầu:** Chạy lại 3 lần một mẫu ngẫu nhiên các ô kill thật (không crash, không timeout) ở ba hệ thống lớn, và đánh dấu ô nào cho kết quả không ổn định (flaky).

**Thời gian:** 2–3 người-ngày; máy: 1–2 ngày (ước lượng lại cho mẫu; chạy lại toàn bộ ô crash/timeout như bản trước cần 3–7 ngày). **Đọc thêm:** [[16]](#ref-16), [[23]](#ref-23), [[2]](#ref-2)

![Hình 4: kill ở subject lớn, tách phần nhờ crash/timeout.](figures/dataset_todo_v2/fig3_crash_kills.png)

- **Hiện trạng:** Ở sqlite, 24% mutant bị kill chỉ nhờ crash/timeout; ở duckdb là 35%. Đáp án chính của paper (`MS_mt_rel_strict`) đã loại mọi ô crash/timeout, nên các ô này không ảnh hưởng Table IV. Lần chạy lại thử đã thấy vài kill biến mất (sqlite 3/50, duckdb 1/17); theo code của `stab_large.py`, mẫu đó lấy từ các ô kill nói chung, không riêng ô crash/timeout.
- **Lý do:** Nếu một phần ô kill thật không lặp lại thì đáp án chính có nhiễu, và hiện chưa biết phần đó lớn bao nhiêu. Chạy lại các ô crash/timeout không trả lời câu hỏi này.

**Các bước:**

1. Lấy mẫu các ô kill thật, chia đều theo MR (đề xuất: 500 ô mỗi hệ thống lớn), và chạy lại 3 lần bằng `stab_large.py`, cùng cấu hình như lần đầu.
2. Ô nào cho kết quả khác nhau giữa các lần thì đánh dấu `flaky`; tính tỷ lệ flaky kèm khoảng tin cậy.
3. Nếu tỷ lệ flaky vượt 2% (đề xuất): chạy lại toàn bộ ô kill thật của hệ thống đó và tính lại Table IV sau khi bỏ ô flaky.
4. (Để sang v2) Chạy lại toàn bộ ô crash/timeout. Chỉ cần khi paper báo cáo đáp án có tính crash (`MS_mt_rel`).

**Bảng 3: kế hoạch lấy mẫu (đề xuất).** Với 500 ô, nếu không thấy ô flaky nào thì cận trên 95% của tỷ lệ flaky là khoảng 0,6% (quy tắc 3/n).

| Gói | Mutant bị kill thật | Ô lấy mẫu | Số lần chạy lại | Ngưỡng chạy lại toàn bộ |
|---|---|---|---|---|
| sqlite | 732 | 500 | 3 | > 2% ô flaky |
| duckdb | 613 | 500 | 3 | > 2% ô flaky |
| z3 | 125 | 500 | 3 | > 2% ô flaky |

**Kết quả:** Biết đáp án chính nhiễu bao nhiêu.

**Nhóm 2 dùng ở:** EXPERIMENT_TODO mục 15 và phần mối đe doạ của paper.

**Nghiệm thu (đạt khi):**

- Mẫu ô kill thật của sqlite, duckdb và z3 đã chạy lại 3 lần.
- Tỷ lệ flaky của từng chương trình, kèm khoảng tin cậy, được ghi trong `subject_meta.json` và phần threats của paper.
- Nếu vượt ngưỡng: paper nói rõ 5 metric đứng đầu có đổi thứ hạng hay không.

### 6. Phát hành tập mutant tối thiểu (TCE để sang v2)

**Yêu cầu:** Phát hành danh sách mutant tối thiểu (`minimal.json`) trong mỗi gói. Việc tìm mutant tương đương bằng TCE để sang v2.

**Thời gian:** 0,5–1 người-ngày; máy: vài giờ. Phần TCE: 4–5 người-ngày theo bản trước, có thể thiếu; cần thử khả thi trước. **Đọc thêm:** [[17]](#ref-17), [[18]](#ref-18), [[31]](#ref-31), [[16]](#ref-16)

- **Hiện trạng:** Chưa gói nào lọc mutant tương đương (trường `equivalent` đang trống). Tập mutant tối thiểu đang được tính lại mỗi lần nạp; bộ nạp hiện tìm file `mutant_subsumption.json`. Chỉ 14–73% mutant bị kill là mutant tối thiểu.
- **Lý do:** Mutant trùng làm một lỗi bị đếm nhiều lần; tập tối thiểu xử lý việc này, và EXPERIMENT_TODO mục 9 cần một tập tối thiểu chính thức. Mutant tương đương chỉ đổi mẫu số của mutation score. Mẫu số là hằng số trong từng chương trình, nên nó không đổi thứ hạng các bộ test, tức không đổi τ nào trong paper.

**Các bước:**

1. Tính tập mutant tối thiểu từ ma trận kill thật trên các cặp hợp lệ và lưu vào mỗi gói; ghi rõ ma trận và cách xử lý crash đã dùng.
2. Thống nhất một tên file (`minimal.json` hoặc `mutant_subsumption.json`) và cho bộ nạp của mteval đọc file này thay vì tính lại.
3. (v2) Thử TCE trên một chương trình nhỏ trước. Mull nhúng mọi mutant vào một file nhị phân (`mull-ir-frontend`), nên không thể biên dịch từng mutant rồi so file trực tiếp; cần một cách tách từng mutant.

**Kết quả:** Mọi người dùng cùng một tập mutant tối thiểu.

**Nghiệm thu (đạt khi):**

- Mọi gói có file tập tối thiểu; bộ nạp dùng file này và cho cùng `MS_mt_min` như cách tính hiện tại.
- Datasheet ghi rõ gói chưa lọc mutant tương đương, và vì sao điều đó không đổi thứ hạng.

### 21. Tự động kiểm tra trước mỗi lần phát hành

**Yêu cầu:** Viết một script kiểm tra mọi điều kiện chất lượng, và chặn phát hành nếu có điều kiện không đạt.

**Thời gian:** 2–3 người-ngày; máy: –. **Đọc thêm:** [[29]](#ref-29), [[34]](#ref-34)

- **Hiện trạng:** Kế hoạch chất lượng đã đề ra script `check_release.py` nhưng chưa ai viết; các bước kiểm tra đang làm tay, rời rạc.
- **Lý do:** Nếu không tự động, lỗi kiểu mục 2 sẽ lặp lại ở mỗi lần phát hành.

**Các bước:**

1. Viết script gom các bước: kiểm tra gói, checksum, catalog, giá trị mẫu.
2. Chạy trong CI và chặn phát hành khi có lỗi.

**Kết quả:** Mọi phiên bản sau đều nhất quán.

**Nghiệm thu (đạt khi):**

- Script phát hiện được lỗi catalog hiện tại, và báo đạt sau khi sửa.
- Không phát hành được khi script báo lỗi.

## P2: Dữ liệu đầy đủ hơn cho metric

### 3. Ghi chính xác phiên bản code của 34 lỗi thật (Defect4MR)

**Yêu cầu:** Với mỗi lỗi thật đã xác minh, ghi mã commit (SHA) của bản lỗi và bản đã sửa, rồi chạy lại để lưu kết quả kiểm tra.

**Thời gian:** 4–6 người-ngày; máy: 1–2 ngày. **Đọc thêm:** [[25]](#ref-25), [[27]](#ref-27)

- **Hiện trạng:** 29/34 lỗi chưa có đủ mã commit; nhiều chỗ chỉ ghi chữ như "before c0b141a…". Chưa có file nào lưu kết quả chạy MR trên bản lỗi và bản đã sửa.
- **Lý do:** Paper nói "MR đúng trên bản đã sửa và bị vi phạm trên bản lỗi" (claim C2), nhưng chưa có dữ liệu chứng minh. Bản `arxiv-short` hiện chỉ nhắc Defect4MR như công trình liên quan; nếu paper không dùng claim C2 thì việc này làm sau khi nộp.

**Các bước:**

1. Dùng `gh api` lấy mã commit; lỗi nào không xác định được thì ghi `unpinned` kèm lý do.
2. Viết `tools/repro/verify_two_arm.py` để chạy MR trên hai bản và lưu `oracle_results.json`.
3. Lỗi nào không cho kết quả như mong đợi thì hạ xuống nhóm "chưa xác minh" (`candidate_full`).

**Kết quả:** Claim C2 có dữ liệu chứng minh.

**Nghiệm thu (đạt khi):**

- 34/34 lỗi có mã commit 40 ký tự, hoặc ghi `unpinned` và không được tính trong con số chính của paper.
- Mọi lỗi đã xác minh có kết quả: bản đã sửa PASS, bản lỗi VIOLATED.

### 7. Đánh dấu các cặp test trùng nhau

**Yêu cầu:** Tìm các cặp test có input giống nhau hoặc chạy qua đúng cùng một đường trong code, và đánh dấu chúng (không xoá).

**Thời gian:** 2–3 người-ngày; máy: vài giờ. **Đọc thêm:** [[12]](#ref-12), [[23]](#ref-23)

- **Hiện trạng:** Chưa có bước nào phát hiện cặp trùng; code chỉ kiểm tra ID không trùng. Chưa có số liệu nào về tỷ lệ cặp trùng nhau. (Con số 93–96% ở tcas và totinfo là tỷ lệ cặp có hai phía đi qua đúng cùng các dòng code; đó là hai phía của một cặp giống nhau, không phải hai cặp trùng nhau.)
- **Lý do:** Cặp trùng làm bộ test trông lớn hơn thực tế, và làm khoảng tin cậy trong phân tích hẹp hơn mức đúng.

**Các bước:**

1. Tính mã hash của input và của coverage; ghi nhóm trùng vào `dup_group` và `trace_group`.
2. Cho lệnh kiểm tra gói in tỷ lệ trùng.
3. Cho bộ chọn suite tuỳ chọn tránh lấy hai cặp cùng nhóm.

**Kết quả:** Biết mỗi MR thật sự có bao nhiêu cặp khác nhau.

**Nhóm 2 dùng ở:** EXPERIMENT_TODO mục 15 (lấy mẫu tránh cặp trùng) và mục 1 (bootstrap theo cặp).

**Nghiệm thu (đạt khi):**

- Mọi cặp có `dup_group` và `trace_group`.
- Có bảng tỷ lệ trùng của 11 chương trình.
- Chương trình nào có input trùng thì Table IV được tính lại và báo độ chênh.

### 8. Lưu input gốc của từng cặp test (đặc trưng input để sang v2)

**Yêu cầu:** Lưu cho mỗi cặp test input gốc của nó (`source_id`). Đặc trưng của input (độ dài, số token…) để sang v2.

**Thời gian:** 2–3 người-ngày cho `source_id` (ước lượng lại; bản trước ghi 4–6 cho cả hai phần); máy: ~1 ngày. **Đọc thêm:** [[28]](#ref-28), [[5]](#ref-5)

![Hình 5: số subject có giá trị cho metric dựa trên input.](figures/dataset_todo_v2/fig4_input_metrics.png)

- **Hiện trạng:** sqlite, duckdb và z3 không ghi cặp nào sinh từ input gốc nào. Gói không có đặc trưng input, nên các metric đo độ đa dạng input không tính được trên phần lớn chương trình (Hình 5).
- **Lý do:** `source_id` cần cho các metric k-MR bậc 2 trở lên, hiện chỉ tính được trên 8 chương trình. Các metric dựa trên input đang cho τ gần 0 trên các chương trình SIR, nên thêm đặc trưng input ít có khả năng đổi kết luận của paper.

**Các bước:**

1. Lấy input gốc của từng cặp từ log của SQLancer và YinYang. Nếu log không còn, ghi rõ gói nào không khôi phục được.
2. Ghi `source_ids` vào gói.
3. (v2) Thêm file `input_features.npz` và cho các metric `TD_*`, `ED_*`, `TSDm` đọc file này.

**Kết quả:** Các metric k-MR bậc 2 trở lên tính được trên cả 11 chương trình.

**Nhóm 2 dùng ở:** EXPERIMENT_TODO mục 12.

**Nghiệm thu (đạt khi):**

- 11 gói có `source_ids`, hoặc ghi rõ gói nào không khôi phục được.
- (v2) Hình 5 vẽ lại có mọi thanh ở mức 11/11.

### 15. Kiểm tra lại các cặp test có chạy ổn định không

**Yêu cầu:** Chạy lại một mẫu cặp test hợp lệ 5 lần trên chương trình gốc để chắc chúng luôn cho cùng kết quả.

**Thời gian:** 1–2 người-ngày; máy: 1–2 ngày. **Đọc thêm:** [[23]](#ref-23)

- **Hiện trạng:** Một cặp được coi là ổn định nếu hai lần chạy cho cùng kết quả.
- **Lý do:** Cặp không ổn định có thể tạo kill giả trên mutant.

**Các bước:**

1. Chạy lại 5 lần khoảng 500 cặp ở mỗi hệ thống lớn và 200 cặp ở mỗi chương trình SIR.
2. Nếu nhiều hơn 1% cặp không ổn định thì kiểm tra lại toàn bộ chương trình đó.

**Kết quả:** Biết bước lọc cặp hợp lệ có bỏ sót không.

**Nghiệm thu (đạt khi):**

- Mỗi chương trình có ≤ 1% cặp không ổn định, hoặc đã được kiểm tra lại toàn bộ.
- Con số có trong phần threats của paper.

## Việc làm chung với Nhóm 2

### 9. Tạo bộ test có chất lượng khác nhau (chuyển sang Nhóm 2)

**Yêu cầu:** Việc này chuyển sang Nhóm 2 (EXPERIMENT_TODO mục 8), vì bộ test được sinh trong `make_suites.py` chứ không nằm trong gói dữ liệu.

**Thời gian:** – (tính trong EXPERIMENT_TODO mục 8). **Đọc thêm:** [[11]](#ref-11), [[12]](#ref-12), [[24]](#ref-24)

![Hình 6: τ thô và τ sau khi kiểm soát kích thước suite.](figures/dataset_todo_v2/fig5_size_control.png)

- **Hiện trạng:** Hiện các bộ test (suite) đều được chọn ngẫu nhiên. Khi đã tính đến kích thước bộ test, mức tương quan của các metric giảm từ khoảng 0.5 xuống 0.1–0.16 (Hình 6).
- **Lý do:** Các bộ test ngẫu nhiên có chất lượng quá giống nhau, nên khó thấy metric nào tốt hơn.
- **Lưu ý phương pháp:** Không sinh bộ test theo mức mutation score (cao/thấp) như bản trước đề xuất: chọn bộ test theo chính đáp án làm tương quan tăng giả. Chỉ tạo khác biệt bằng cơ chế không dùng đáp án (thành phần MR, nguồn input, trọng số lấy mẫu ngẫu nhiên), và báo kết quả riêng, không gộp vào Table IV.

**Việc của Nhóm 1:** không có, trừ khi Nhóm 2 cần thêm dữ liệu.

**Nghiệm thu (đạt khi):**

- EXPERIMENT_TODO mục 8 đạt.

### 14. Chứng minh mutant đại diện được cho lỗi thật (Nhóm 2 chạy)

**Yêu cầu:** Nhóm 2 chạy script có sẵn (EXPERIMENT_TODO mục 10); Nhóm 1 chỉ cung cấp và xác nhận dữ liệu lỗi.

**Thời gian:** 0,5 người-ngày (hỗ trợ); máy: –. **Đọc thêm:** [[30]](#ref-30), [[13]](#ref-13), [[14]](#ref-14), [[15]](#ref-15), [[20]](#ref-20)

- **Hiện trạng:** Đã có script `run_mutant_fault_coupling.py` làm theo Andrews et al. nhưng kết quả chưa có trong paper. `SUMMARY.md` mục 11 đã có tương quan theo từng lỗi; số lỗi dùng được ít (tcas 35, các gói SIR khác 3–6, sqlite 1).
- **Lý do:** Paper dùng mutation score làm thước đo chính; cần chứng minh thước đo này liên quan đến lỗi thật.

**Các bước:**

1. Xác nhận với Nhóm 2 danh sách lỗi cài sẵn và trạng thái build của từng lỗi.
2. Giao lại dữ liệu lỗi của sqlite khi mục 11 xong.

**Kết quả:** Biết xếp hạng metric theo mutant có giống xếp hạng theo lỗi thật không.

**Nghiệm thu (đạt khi):**

- EXPERIMENT_TODO mục 10 đạt.
- Chỉ có một bản kết quả cho phân tích này.

### 17. Tính xem cần bao nhiêu chương trình (dùng kết quả của Nhóm 2)

**Yêu cầu:** Dùng kết quả mô phỏng của Nhóm 2 (EXPERIMENT_TODO mục 7) để chọn số chương trình mục tiêu cho v2.

**Thời gian:** 0,5 người-ngày; máy: –. **Đọc thêm:** [[21]](#ref-21), [[22]](#ref-22), [[24]](#ref-24)

- **Hiện trạng:** Kết quả gộp dựa trên 11 chương trình, và các metric tốt nhất cho kết quả khác nhau nhiều giữa các chương trình (I² 83–88%). Ví dụ `C_hit_diff` có τ = 0.161, khoảng tin cậy [0.078, 0.242].
- **Lý do:** Khi kết quả khác nhau nhiều giữa các chương trình, chỉ thêm chương trình mới thu hẹp được khoảng tin cậy.

**Các bước:**

1. Nhận từ Nhóm 2 bảng độ rộng khoảng tin cậy theo số chương trình (11, 15, 20, 25).
2. Chọn số chương trình mục tiêu cho v2.

**Kết quả:** Số chương trình cần thêm có căn cứ.

**Nghiệm thu (đạt khi):**

- Có bảng độ rộng khoảng tin cậy theo số chương trình.
- Mục 10 và 11 dùng con số chọn được.

## P3: Mở rộng (v2)

### 10. Thêm chương trình cỡ trung bình

**Yêu cầu:** Thêm 2–3 chương trình cỡ 5–50 nghìn dòng code, mỗi chương trình có ít nhất 4 MR.

**Thời gian:** 10–16 người-ngày; máy: 5–10 ngày. **Đọc thêm:** [[6]](#ref-6), [[4]](#ref-4), [[24]](#ref-24), [[21]](#ref-21)

![Hình 7: số subject theo tier và mục tiêu.](figures/dataset_todo_v2/fig6_tiers.png)

- **Hiện trạng:** Có 7 chương trình nhỏ, 3 chương trình lớn, nhưng chỉ 1 chương trình cỡ trung bình (grep). Mỗi chương trình SIR chỉ có 3 MR.
- **Lý do:** Không thể kết luận gì về chương trình cỡ trung bình khi chỉ có một chương trình.

**Các bước:**

1. Chọn chương trình có MR đã được công bố (ứng viên: pocketfft, SuiteSparse, SUNDIALS). Kiểm tra cỡ trước khi chọn: một mục pocketfft trong catalog ghi 3.200 dòng, dưới ngưỡng 5 nghìn.
2. Chạy quy trình build hiện có, dùng bộ toán tử `cxx_default`.
3. Đóng gói, kiểm tra và đưa lên Zenodo.

**Kết quả:** Có kết luận riêng cho từng cỡ chương trình.

**Nghiệm thu (đạt khi):**

- Có ít nhất 3 chương trình cỡ trung bình; gói kiểm tra 0 lỗi và có DOI.
- Paper có kết quả theo từng cỡ chương trình.

### 11. Thêm lỗi thật cho các hệ thống lớn

**Yêu cầu:** Thu thập lỗi thật đã được báo cáo của SQLite, DuckDB và Z3 mà bộ test phát hiện được; số lỗi mục tiêu đặt sau bước 1.

**Thời gian:** 8–12 người-ngày (thêm 0,5 cho bước 1); máy: 3–5 ngày. **Đọc thêm:** [[13]](#ref-13), [[14]](#ref-14), [[7]](#ref-7), [[8]](#ref-8), [[9]](#ref-9)

![Hình 8: lỗi thật/lỗi cài sẵn bị phát hiện theo subject.](figures/dataset_todo_v2/fig7_real_faults.png)

- **Hiện trạng:** Trong 83 lỗi thật của sqlite chỉ 1 lỗi bị phát hiện; duckdb và z3 không có lỗi thật nào (Hình 8).
- **Lý do:** Chưa trả lời được câu hỏi quan trọng: metric có dự đoán được việc tìm ra lỗi thật không.

**Các bước:**

1. Trước hết bỏ khoảng 0,5 ngày tìm hiểu vì sao 82/83 lỗi của sqlite không bị các cặp hiện có phát hiện (thiếu loại câu lệnh, thiếu MR, hay lỗi cần cấu hình riêng).
2. Thu thập lỗi do SQLancer (SQLite, DuckDB) và YinYang (Z3) tìm ra, có commit sửa.
3. Build bản lỗi và bản đã sửa, chạy các cặp test, lưu vào `realbugs.json`.

**Kết quả:** Có dữ liệu lỗi thật cho các hệ thống lớn.

**Nhóm 2 dùng ở:** EXPERIMENT_TODO mục 10 (đáp án lỗi thật cho SQLite).

**Nghiệm thu (đạt khi):**

- Số lỗi mục tiêu được đặt lại sau bước 1. Ngưỡng 10 lỗi mỗi hệ thống của bản trước chỉ giữ nếu đạt được mà không phải thêm cặp test nhắm riêng vào từng lỗi.
- Mỗi lỗi có commit sửa và kết quả chạy trên hai bản.

### 12. Ghi lại cách sinh bộ test của hệ thống lớn

**Yêu cầu:** Ghi seed sinh ngẫu nhiên của bộ test, và sinh thêm vài bộ khác để đo kết quả thay đổi bao nhiêu.

**Thời gian:** 3–4 người-ngày; máy: 2–5 ngày. **Đọc thêm:** [[7]](#ref-7), [[8]](#ref-8), [[9]](#ref-9), [[1]](#ref-1)

- **Hiện trạng:** Bộ test của mỗi DBMS sinh từ một database ngẫu nhiên, không ghi seed. Ba bộ sinh thêm cho sqlite cho kết quả MC khác nhau (1.25–1.90%, bộ trong gói là 1.05%).
- **Lý do:** Người khác không tạo lại được đúng bộ test, và chưa biết kết quả phụ thuộc vào bộ test bao nhiêu.

**Các bước:**

1. Ghi seed và database vào gói.
2. Sinh thêm 2–3 bộ test với seed khác cho mỗi hệ thống lớn.
3. Báo cáo kết quả thay đổi bao nhiêu giữa các bộ.

**Kết quả:** Tạo lại được bộ test và biết mức sai lệch do bộ test.

**Nghiệm thu (đạt khi):**

- Sinh lại từ seed cho đúng bộ test cũ (cùng SHA-256).
- Có ít nhất 3 bộ test cho mỗi hệ thống lớn.
- Mức sai lệch được đưa vào phần threats của paper.

## P4: Bằng chứng bổ sung, để sau

### 13. Kiểm tra bằng tay các kết quả kill không ổn định ở hệ thống lớn

**Yêu cầu:** Hai người kiểm tra bằng tay các ô kill mà lần chạy lại ở mục 5 cho kết quả khác, cộng một mẫu nhỏ ô ổn định, ở ba hệ thống lớn.

**Thời gian:** 3–4 người-ngày (ước lượng lại; bản trước ghi 8–12 cho cả 11 chương trình); máy: –. **Đọc thêm:** [[32]](#ref-32), [[33]](#ref-33), [[1]](#ref-1)

- **Hiện trạng:** Mọi kết quả kill do script tự quyết. Đã từng có 2 869/43 739 kết quả kill của sqlite phải loại vì chạy lại không ra như cũ. Các chương trình SIR nhỏ và được kiểm tra bằng chạy lại ở mục 15.
- **Lý do:** Reviewer sẽ hỏi dữ liệu kill đúng đến đâu, và hiện chưa có con số nào trả lời. Chạy lại tự động (mục 5) trả lời phần lớn câu hỏi; kiểm tra tay chỉ cần ở chỗ máy không tự kết luận được.

**Các bước:**

1. Lấy mọi ô flaky của mục 5 và 30 ô ổn định mỗi hệ thống lớn (đề xuất).
2. Viết hướng dẫn gán nhãn; hai người gán nhãn độc lập.
3. Tính độ đồng thuận giữa hai người (Cohen's κ) và tỷ lệ kill đúng.

**Bảng 4: mẫu gán nhãn (đề xuất).**

| Tầng | Lấy từ | Số ô mỗi hệ thống lớn | Người gán |
|---|---|---|---|
| Ô flaky | toàn bộ ô flaky của mục 5 | tất cả | 2, độc lập |
| Ô ổn định | ngẫu nhiên trong ô kill thật | 30 | 2, độc lập |

**Kết quả:** Paper có câu "X% kết quả kill là đúng".

**Nghiệm thu (đạt khi):**

- Độ đồng thuận κ ≥ 0.6.
- Ít nhất 95% ô ổn định trong mẫu là kill đúng (đề xuất).
- File nhãn được công bố cùng gói.

### 16. Đo lại coverage bằng một công cụ khác

**Yêu cầu:** Đo lại coverage của một mẫu cặp bằng `llvm-cov` và so với kết quả của `gcov`.

**Thời gian:** 3–4 người-ngày; máy: ~1 ngày. **Đọc thêm:** [[1]](#ref-1)

- **Hiện trạng:** Coverage chỉ được đo bằng một công cụ (gcov). Đã có vài trường hợp bất thường ở z3 và print_tokens2.
- **Lý do:** Nếu công cụ đo sai thì các metric dựa trên coverage cũng sai.

**Các bước:**

1. Build lại chương trình với coverage của clang.
2. Đo lại 100 cặp mỗi chương trình bằng `llvm-cov`.
3. So mức trùng khớp các dòng được chạy giữa hai công cụ.

**Kết quả:** Loại được nghi ngờ sai do công cụ đo.

**Nghiệm thu (đạt khi):**

- Hai công cụ trùng khớp ít nhất 95% số dòng (đề xuất), hoặc giải thích được chỗ lệch.
- Hai trường hợp bất thường đã có kết luận.

### 18. Thêm chương trình viết bằng ngôn ngữ khác C/C++

**Yêu cầu:** Thêm ít nhất 1 chương trình Java hoặc Python có MR đã công bố, đóng gói cùng định dạng.

**Thời gian:** 15–25 người-ngày; máy: 3–5 ngày. **Đọc thêm:** [[13]](#ref-13), [[27]](#ref-27), [[18]](#ref-18), [[24]](#ref-24)

- **Hiện trạng:** Cả 11 chương trình đều viết bằng C/C++ và dùng cùng một công cụ mutation (Mull).
- **Lý do:** Reviewer sẽ hỏi kết quả có đúng với ngôn ngữ khác không; đây là điểm yếu lớn nhất. Trong paper hiện tại, ghi đây là hạn chế.

**Các bước:**

1. Chọn 1–2 chương trình Java (công cụ PIT) hoặc Python (mutmut).
2. Viết phần chuyển đổi để xuất đúng định dạng gói `mteval-package/1`.

**Kết quả:** Kết luận của paper không bị giới hạn trong C/C++.

**Nghiệm thu (đạt khi):**

- Có ít nhất 1 gói ngoài C/C++, kiểm tra 0 lỗi, có trên Zenodo.
- Paper có kết quả riêng cho gói này.

### 19. Lưu thời gian chạy

**Yêu cầu:** Lưu thời gian chạy của từng cặp test và từng lần chạy trên mutant, kèm cấu hình máy.

**Thời gian:** 2–3 người-ngày; máy: vài giờ (hoặc ~10 ngày nếu log không có thời gian). **Đọc thêm:** [[1]](#ref-1)

- **Hiện trạng:** Chỉ SIR có thời gian chạy từng phía; hệ thống lớn chỉ có tổng thời gian mỗi cặp; không có thời gian chạy trên mutant.
- **Lý do:** Không kiểm tra được metric nào rẻ hay đắt.

**Các bước:**

1. Ghi thời gian từng phía của mỗi cặp và từng lần chạy trên mutant.
2. Ghi CPU, số core, RAM vào `subject_meta.json`.

**Kết quả:** So sánh được chi phí giữa các metric.

**Nghiệm thu (đạt khi):**

- Không thiếu giá trị thời gian nào.
- Paper có bảng chi phí theo metric.

### 20. Cho người ngoài nhóm chạy lại toàn bộ

**Yêu cầu:** Một người ngoài nhóm chạy một lệnh duy nhất và tạo lại được mọi bảng, hình trong paper.

**Thời gian:** 3–5 người-ngày; máy: ~1 ngày. **Đọc thêm:** [[34]](#ref-34), [[2]](#ref-2)

- **Hiện trạng:** Đã có `tools/repro/reproduce_all.sh` nhưng mới chạy test và kiểm tra dữ liệu, chưa tạo lại bảng và hình. Chưa ai ngoài nhóm thử.
- **Lý do:** Đây là điều kiện để nhận badge ACM ở artifact track.

**Các bước:**

1. Mở rộng script: tải dữ liệu từ Zenodo, kiểm tra checksum, tạo lại bảng và hình. Phần tạo bảng và hình gọi lại lệnh `make paper-assets` của Nhóm 2 (EXPERIMENT_TODO mục 5), không viết lệnh thứ hai.
2. Cố định phiên bản Docker image.
3. Nhờ một người ngoài nhóm chạy thử và ghi lại khó khăn.

**Kết quả:** Đủ điều kiện xin badge.

**Nghiệm thu (đạt khi):**

- Chạy thành công trên máy sạch, không phải sửa tay.
- Bảng tạo lại khớp paper trong sai số đã ghi.
- Người chạy thử không phải hỏi nhóm.

## Thứ tự gợi ý

1. Mục 1, 2, 22: làm ngay trên dữ liệu có sẵn (5–7 người-ngày).
2. Mục 4, 5, 6, 21: đáp án đáng tin hơn và phát hành không lặp lại lỗi (5,5–9 người-ngày).
3. Mục 7, 8, 15; rồi mục 3 nếu paper dùng claim C2 (9–14 người-ngày).
4. Sau khi nộp (v2): mục 10, 11, 12, 13, 16, 18, 19, 20, cùng phần TCE của mục 6 và phần đặc trưng input của mục 8 (khoảng 54–82 người-ngày).

Tổng trước khi nộp: khoảng 20–30 người-ngày. Mục 9, 14 và 17 được tính trong kế hoạch của Nhóm 2. Các mốc chung với Nhóm 2 (M0–M3) nằm ở phần "Liên kết giữa hai nhóm".

## Tài liệu tham khảo

<a id="ref-1"></a>[1] J. Ba, Y. Jiang, M. Rigger. Metamorphic Coverage. Proc. ACM Softw. Eng. 3(ISSTA): 293–315, 2026. doi:10.1145/3832104

<a id="ref-2"></a>[2] J. Ba, Y. Jiang, M. Rigger. Metamorphic Coverage artifact. https://github.com/nus-test/metamorphic_coverage, commit 5d52863, 2026

<a id="ref-3"></a>[3] T. Y. Chen, S. C. Cheung, S. M. Yiu. Metamorphic Testing: A New Approach for Generating Next Test Cases. Tech. Rep. HKUST-CS98-01, HKUST, 1998

<a id="ref-4"></a>[4] X. Xie, W. E. Wong, T. Y. Chen, B. Xu. Metamorphic Slice: An Application in Spectrum-Based Fault Localization. Inf. Softw. Technol. 55(5): 866–879, 2013. doi:10.1016/j.infsof.2012.08.008

<a id="ref-5"></a>[5] Y. Cao, Z. Q. Zhou, T. Y. Chen. On the Correlation between the Effectiveness of Metamorphic Relations and Dissimilarities of Test Case Executions. Proc. QSIC, 153–162, 2013. doi:10.1109/QSIC.2013.43

<a id="ref-6"></a>[6] H. Do, S. Elbaum, G. Rothermel. Supporting Controlled Experimentation with Testing Techniques: An Infrastructure and its Potential Impact. Empir. Softw. Eng. 10(4): 405–435, 2005. doi:10.1007/s10664-005-3861-2

<a id="ref-7"></a>[7] M. Rigger, Z. Su. Finding Bugs in Database Systems via Query Partitioning. Proc. ACM Program. Lang. 4(OOPSLA): 1–30, 2020. doi:10.1145/3428279

<a id="ref-8"></a>[8] M. Rigger, Z. Su. Detecting Optimization Bugs in Database Engines via Non-Optimizing Reference Engine Construction. Proc. ESEC/FSE, 1140–1152, 2020. doi:10.1145/3368089.3409710

<a id="ref-9"></a>[9] D. Winterer, C. Zhang, Z. Su. Validating SMT Solvers via Semantic Fusion. Proc. PLDI, 718–730, 2020. doi:10.1145/3385412.3385985

<a id="ref-10"></a>[10] A. Denisov, S. Pankevich. Mull It Over: Mutation Testing Based on LLVM. Proc. ICSTW, 25–31, 2018. doi:10.1109/ICSTW.2018.00024

<a id="ref-11"></a>[11] L. Inozemtseva, R. Holmes. Coverage Is Not Strongly Correlated with Test Suite Effectiveness. Proc. ICSE, 435–445, 2014. doi:10.1145/2568225.2568271

<a id="ref-12"></a>[12] Y. T. Chen, R. Gopinath, A. Tadakamalla, M. D. Ernst, R. Holmes, G. Fraser, P. Ammann, R. Just. Revisiting the Relationship between Fault Detection, Test Adequacy Criteria, and Test Set Size. Proc. ASE, 237–249, 2020. doi:10.1145/3324884.3416667

<a id="ref-13"></a>[13] R. Just, D. Jalali, L. Inozemtseva, M. D. Ernst, R. Holmes, G. Fraser. Are Mutants a Valid Substitute for Real Faults in Software Testing? Proc. FSE, 654–665, 2014. doi:10.1145/2635868.2635929

<a id="ref-14"></a>[14] M. Papadakis, D. Shin, S. Yoo, D.-H. Bae. Are Mutation Scores Correlated with Real Fault Detection? Proc. ICSE, 537–548, 2018. doi:10.1145/3180155.3180183

<a id="ref-15"></a>[15] G. Gay, A. Salahirad. How Closely Are Common Mutation Operators Coupled to Real Faults? Proc. ICST, 129–140, 2023. doi:10.1109/ICST57152.2023.00021

<a id="ref-16"></a>[16] M. Papadakis, C. Henard, M. Harman, Y. Jia, Y. Le Traon. Threats to the Validity of Mutation-Based Test Assessment. Proc. ISSTA, 354–365, 2016. doi:10.1145/2931037.2931040

<a id="ref-17"></a>[17] M. Papadakis, Y. Jia, M. Harman, Y. Le Traon. Trivial Compiler Equivalence: A Large Scale Empirical Study of a Simple, Fast and Effective Equivalent Mutant Detection Technique. Proc. ICSE, 936–946, 2015. doi:10.1109/ICSE.2015.103

<a id="ref-18"></a>[18] B. Kushigian, S. J. Kaufman, R. Featherman, H. Potter, A. Madadi, R. Just. Equivalent Mutants in the Wild: Identifying and Efficiently Suppressing Equivalent Mutants for Java Programs. Proc. ISSTA, 654–665, 2024. doi:10.1145/3650212.3680310

<a id="ref-19"></a>[19] P. Ammann, J. Offutt. Introduction to Software Testing, 2nd ed. Cambridge University Press, 2016. doi:10.1017/9781316771273

<a id="ref-20"></a>[20] T. Titcheu Chekam, M. Papadakis, T. F. Bissyandé, Y. Le Traon, K. Sen. Selecting Fault Revealing Mutants. Empir. Softw. Eng. 25(1): 434–487, 2020. doi:10.1007/s10664-019-09778-7

<a id="ref-21"></a>[21] R. DerSimonian, N. Laird. Meta-Analysis in Clinical Trials. Control. Clin. Trials 7(3): 177–188, 1986. doi:10.1016/0197-2456(86)90046-2

<a id="ref-22"></a>[22] J. IntHout, J. P. A. Ioannidis, G. F. Borm. The Hartung–Knapp–Sidik–Jonkman Method for Random Effects Meta-Analysis Is Straightforward and Considerably Outperforms the Standard DerSimonian–Laird Method. BMC Med. Res. Methodol. 14: 25, 2014. doi:10.1186/1471-2288-14-25

<a id="ref-23"></a>[23] A. Arcuri, L. Briand. A Hitchhiker's Guide to Statistical Tests for Assessing Randomized Algorithms in Software Engineering. Softw. Test. Verif. Reliab. 24(3): 219–250, 2014. doi:10.1002/stvr.1486

<a id="ref-24"></a>[24] C. Wohlin, P. Runeson, M. Höst, M. C. Ohlsson, B. Regnell, A. Wesslén. Experimentation in Software Engineering, 2nd ed. Springer, 2024. doi:10.1007/978-3-662-69306-3

<a id="ref-25"></a>[25] M. Li, X. Yang, J. Liu, S. Yan. Defect4MR: An Industrial-Grade Benchmark of Real, Reproduced Defects for Metamorphic Relation Research. Zenodo, version 1.0.1, 2026. doi:10.5281/zenodo.21203937

<a id="ref-26"></a>[26] Nhóm MTEval. MTEval v1: Metamorphic Test Pairs, Coverage and Mutant Kill Matrices. Zenodo, v1.0, CC-BY-4.0, 2026. doi:10.5281/zenodo.24424157

<a id="ref-27"></a>[27] R. Just, D. Jalali, M. D. Ernst. Defects4J: A Database of Existing Faults to Enable Controlled Testing Studies for Java Programs. Proc. ISSTA (Tool Demo), 437–440, 2014. doi:10.1145/2610384.2628055

<a id="ref-28"></a>[28] R. Feldt, S. Poulding, D. Clark, S. Yoo. Test Set Diameter: Quantifying the Diversity of Sets of Test Cases. Proc. ICST, 223–233, 2016. doi:10.1109/ICST.2016.33

<a id="ref-29"></a>[29] T. Gebru et al. Datasheets for Datasets. Commun. ACM 64(12), 2021. (Chưa có trong references.bib; cần đối chiếu số trang và DOI.)

<a id="ref-30"></a>[30] J. H. Andrews, L. C. Briand, Y. Labiche. Is Mutation an Appropriate Tool for Testing Experiments? Proc. ICSE, 2005. (Chưa có trong references.bib; cần đối chiếu số trang và DOI.)

<a id="ref-31"></a>[31] P. Ammann, M. E. Delamaro, J. Offutt. Establishing Theoretical Minimal Sets of Mutants. Proc. ICST, 2014. (Chưa có trong references.bib; cần đối chiếu số trang và DOI.)

<a id="ref-32"></a>[32] J. Cohen. A Coefficient of Agreement for Nominal Scales. Educ. Psychol. Meas. 20(1), 1960. (Chưa có trong references.bib; cần đối chiếu số trang và DOI.)

<a id="ref-33"></a>[33] J. R. Landis, G. G. Koch. The Measurement of Observer Agreement for Categorical Data. Biometrics 33(1), 1977. (Chưa có trong references.bib; cần đối chiếu số trang và DOI.)

<a id="ref-34"></a>[34] ACM. Artifact Review and Badging, Version 1.1. https://www.acm.org/publications/policies/artifact-review-and-badging-current (cần kiểm tra lại đường dẫn).
