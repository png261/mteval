# Danh sách việc: mỗi RQ có một kết luận rõ (v3)

Ngày lập: 18/12/2026. Mục tiêu: dùng benchmark + framework để mỗi RQ trả lời được trong một câu, có con số, CI và lời khuyên dùng được. Bản trước: `PAPER_TODO_v2.md` (độ dễ hiểu, đã làm phần lớn; mục 2 "một phân tích chính" được thay bằng tài liệu này). Liên quan: `EXPERIMENT_TODO_v1.md` mục 1, 2, 6, 7.

> **Trạng thái 18/12/2026:** đã làm mục 2–4. Thiết kế ghi ở `PROTOCOL.md` mục 4 (chốt *sau* khi có kết quả sơ bộ; ghi rõ trong bài). Fu: dùng `A_kMR3_branch` (bài gốc khuyên k = 3 cho độ phủ nhánh, Mục V-A), không phải k = 1. Script `full_v1/paper_v3.py` → `results/meta_v3/` và `paper/content/{vi,en}/tables/{v3-numbers,table5-rq1-primary,table6-rq3-identical}.tex`. Dữ liệu: 7 hệ thống SIR tái lập khớp 4 chữ số từ gói Zenodo v1; 4 hệ thống lớn chưa chạy lại. Bài vi + en đã viết lại, 6 định dạng build sạch. Còn lại: mục 1 (nhóm duyệt thiết kế) và mục 5 (trưởng nhóm kiểm tra cuối).

## Tóm tắt

- **Một phân tích duy nhất:** phân tích `full_v1` (chia đều ⌊k/m⌋), lấy **hệ thống làm đơn vị**. Bỏ phân tích kiểm tra chéo (Dirichlet thổi phồng lợi thế của MC: +0,17 so với +0,11 khi chia đều).
- **Chỉ so sánh bản gốc:** 5 cách đo, mỗi bài một cách đo, với baseline độ phủ nhánh. Holm trên 5.
- **Không cần chạy lại trên server:** τ_b của từng hệ thống đã có trong `full_v1/results/meta/table4_rq1.csv`; chỉ cần một script phân tích nhỏ.
- **Kết quả dự kiến không mạnh hơn mà rõ hơn:** báo giới hạn trên của lợi ích thay vì "không có ý nghĩa".

| # | Việc | Ai | Phụ thuộc | Công sức |
|---|---|---|---|---|
| 1 | Nhóm chốt thiết kế (ghi vào `PROTOCOL.md` trước khi phân tích) | cả nhóm | – | 1 buổi họp |
| 2 | Xác minh bản gốc của các cách đo | Nhóm 2 | 1 | 0,5 ngày |
| 3 | Script phân tích theo hệ thống | Nhóm 2 / Claude | 1, 2 | 0,5 ngày |
| 4 | Viết lại bài | Trưởng nhóm / Claude | 3 | 1 ngày |
| 5 | Kiểm tra cuối | Trưởng nhóm | 4 | 0,5 ngày |

---

## 1. Nhóm chốt thiết kế (P0, làm trước mọi phân tích)

- [ ] **Một phân tích chính:** `full_v1`, chia đều, $k = 100$; hệ thống là đơn vị phân tích (CI t với 10 bậc tự do, hoặc HKSJ).
- [ ] **Baseline:** `C_branch` là mốc chính, `C_line` báo kèm (`C_line` là hằng số ở tcas). Random giữ làm sàn.
- [ ] **5 cách đo kiểm định (mỗi bài gốc một cách đo):**
  | Bài | Cách đo | Lý do chọn |
  |---|---|---|
  | Ba et al. | `MC_line` | mặc định của bài, đã đối chiếu code gốc |
  | Cao et al. | `BCMD` | tốt nhất trong 6 khoảng cách của bài |
  | Fu et al. | `A_kMR1_branch` (chờ mục 2) | tính được ở 11 hệ thống |
  | Giramata et al. | TD = `TD_lexical` + `TD_tfidf` | 2/6 thành phần không cần mô hình ngôn ngữ |
  | Feldt et al. | `TSDm` | chuyển từng dòng từ code gốc |
- [ ] **Holm trên 5 phép kiểm định**, α = 0,05; biên tương đương ±0,05.
- [ ] **Biến thể và cách đo khác:** biến thể của bài gốc (MC_branch, SCMD, SFHD, BFHD, k-MR k=2, …) chỉ để kiểm tra độ bền, không có Holm; `mc_hit` (chỉ có trong artifact) và cách đo do nhóm tự đề xuất là khám phá.
- [ ] **RQ3:** biến dự báo là tỷ lệ cặp chạy giống hệt (đo từ trace, không cần mutant); ghi rõ là phân tích hậu kiểm.
- [ ] Ghi tất cả vào `code/docs/PROTOCOL.md`, có ngày, **trước** khi chạy mục 3.

## 2. Xác minh bản gốc (P0)

- [ ] Đọc lại Fu et al. (arXiv:2412.20692): bài dùng giá trị $k$ nào và độ phủ nào (lệnh hay nhánh)?
- [ ] Giramata et al.: điểm FDS cộng các thành phần thế nào (tổng hay trung bình, có chuẩn hoá không)? Đăng ký cách đo `TD_giramata` kèm test.
- [ ] TD chỉ tính được ở replace (1 hệ thống có input dạng văn bản): ghi rõ là **không đánh giá được qua các hệ thống**, đưa vào Threats.
- [ ] MTcoverage (Liu et al., QRS-C 2024): tìm bài và xác minh định nghĩa. Nếu khớp, thêm làm cách đo thứ 6; nếu không, giữ là khám phá.

## 3. Script phân tích theo hệ thống (P0)

Đầu vào: `experiments/full_v1/results/meta/table4_rq1.csv` (đã commit), tỷ lệ cặp giống hệt của từng hệ thống. Đầu ra: `experiments/outputs/` và bảng/macro cho bài.

- [ ] Δτ(X) = τ_b(X) − τ_b(C_branch) theo từng hệ thống; trung bình, CI 95%, số hệ thống dương; Holm trên 5.
- [ ] Nhãn cho mỗi cách đo: **hơn** (CI > 0 sau Holm) / **tương đương** (CI trong ±0,05) / **không hơn, nhiều nhất +x** (cận trên CI) / **kém hơn**.
- [ ] Kiểm tra độ bền: lặp lại với `C_line`, $k = 25$, MS_crash, MS_min và các biến thể.
- [ ] RQ3: hồi quy meta Δτ(MC_line) theo tỷ lệ cặp giống hệt; báo độ dốc, CI, p.
- [ ] Power: số hệ thống cần để CI của MC loại được 0 (ước lượng thô hiện tại: 40–50).
- [ ] Sinh bảng `.tex` và macro số liệu (theo kiểu `tv2-numbers.tex`), không gõ số bằng tay.

**Xem trước** (tính ngày 18/12 từ `table4_rq1.csv`, so với C_branch, $k = 100$):

| Cách đo | n | Δτ [95% CI] | Dương | Nhãn dự kiến |
|---|---|---|---|---|
| MC_line | 11 | +0,05 [−0,08; +0,17] | 7/11 | chưa kết luận |
| BCMD | 11 | −0,04 [−0,13; +0,05] | 4/11 | không hơn, nhiều nhất +0,05 |
| k-MR (k=1, branch) | 11 | −0,02 [−0,06; +0,02] | 1/11 | không hơn, nhiều nhất +0,02 |
| TSDm | 6 | −0,08 [−0,14; −0,01] | 1/6 | kém hơn (p = 0,03 chưa hiệu chỉnh) |
| TD | 1 | – | – | không đánh giá được |

RQ3: độ dốc −0,02 cho mỗi 10% cặp giống hệt (p = 0,15); nhóm ít cặp giống hệt +0,11, nhóm nhiều −0,06.

## 4. Viết lại bài (P0, sau mục 3; sửa `vi/` trước, mirror sang `en/`)

- [ ] **II-B + Bảng III:** 5 bài gốc + baseline; bỏ nhóm "tần suất thực thi" (FHD về với Cao, mc_hit sang khám phá); một câu: Cao và Giramata đánh giá theo MR/cặp, việc gộp lên bộ test là của nhóm.
- [ ] **IV-A:** baseline chính là độ phủ nhánh; nói rõ Random chỉ là sàn.
- [ ] **IV-C:** một phép kiểm định (hệ thống là đơn vị, Holm trên 5); quy tắc chọn cách đo (theo bài gốc, chọn trước); bốn nhãn quyết định.
- [ ] **Bảng IV:** đánh dấu 5 dòng chính; caption giải thích. **Bỏ Bảng V** và đoạn "phân tích kiểm tra chéo"; Bảng VI, VIII xem lại.
- [ ] **RQ1:** mỗi cách đo một nhãn + cận trên; một câu về độ bền qua biến thể.
- [ ] **RQ2:** giữ; thêm con số Dirichlet thổi phồng Δτ (+0,17 so với +0,11).
- [ ] **RQ3:** MC giúp rõ ở replace, grep, DuckDB, không giúp ở tot_info; tỷ lệ cặp giống hệt cùng hướng nhưng chưa đủ bằng chứng (giả thuyết).
- [ ] **Hướng dẫn (VI-A):** ba lời khuyên theo mức chắc chắn:
  1. Khi đánh giá tiêu chí: cố định kích thước, đánh giá trong từng tổ hợp MR (RQ2, chắc chắn cao).
  2. Mặc định dùng độ phủ nhánh; BCMD, k-MR, TSDm không hơn (RQ1, khá cao).
  3. Chỉ thêm MC bên cạnh độ phủ khi hai bên thường chạy khác nhau (RQ3, giả thuyết).
- [ ] **Threats:** phân tích hậu kiểm của RQ3; TD chỉ 1 hệ thống, 2/6 thành phần; công thức Cao lấy từ mô tả thứ cấp; 11 hệ thống → power thấp.
- [ ] **Abstract, Kết quả chính (Intro), Conclusion** theo câu kết luận:
  > Chưa tiêu chí dành riêng cho MT nào hơn độ phủ nhánh một cách đáng tin, nên độ phủ nhánh vẫn là lựa chọn mặc định. MC giúp rõ ở một số hệ thống; đặc điểm chung của chúng (hai bên thường chạy khác nhau) đo được không cần mutant và là giả thuyết cần kiểm chứng. Đánh giá tiêu chí mà không kiểm soát cách ghép bộ test sẽ phóng đại kết quả.
- [ ] **Future work:** benchmark lớn hơn (40–50 hệ thống, ≥ 3–4 hệ thống mỗi thể loại) → `DATASET_TODO_v2.md`.

## 5. Kiểm tra cuối (P0)

- [ ] Cả bài chỉ còn **một** con số cho lợi thế của MC; không còn "Bảng V", "Dirichlet", "kiểm tra chéo" trong phần thân.
- [ ] Mọi con số lấy từ macro do script sinh ra.
- [ ] Build đủ 6 format, không có tham chiếu lỗi.
- [ ] Người đọc lạ: tóm tắt đúng 3 kết luận và 3 lời khuyên trong 3 câu.
- [ ] Báo người phụ trách các tệp đã sửa; PR vào `main`.

## Không làm (đã cân nhắc)

- **Kết luận theo thể loại chương trình:** 3/6 thể loại chỉ có 1 hệ thống, và ngay trong cùng thể loại kết quả đã ngược nhau (MC: DuckDB 0,39, SQLite 0,12). Đưa vào Future work.
- **Chạy lại `tv2_v5` hoặc chấm điểm lại trên server:** sai số giữa các hệ thống lớn hơn hẳn sai số trong từng hệ thống, nên tăng B hay chạy lại không đổi kết luận.
- **Chỉnh thiết kế sau khi thấy kết quả:** mọi lựa chọn ở mục 1 phải chốt trước mục 3.
