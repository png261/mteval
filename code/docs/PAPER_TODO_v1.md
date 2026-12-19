# Danh sách cải thiện cách viết bài báo MTEval (v1)

Ngày lập: 17/12/2026. Phạm vi: văn bản trong `paper/content/` (sửa `vi/` trước, mirror sang `en/`, build lại cả 6 format). Mục tiêu: bài dễ hiểu và ngắn gọn hơn, **không đổi kết quả hay số liệu**. Số từ đo trên `en/`: thân bài khoảng 11.000 từ. Liên quan: `EXPERIMENT_TODO_v1.md` mục 4 (giới hạn trang), mục 2 (thống nhất hai phân tích).

## Trạng thái (17/12/2026)

Đã làm (chưa commit): mục 1 (system/package, MC$_{line}$, MS/MS$_{crash}$/MS$_{min}$, "phân tích kiểm tra chéo"), 2, 3 (rút gọn; chi tiết chuyển vào comment đầu tệp RQ1), 4, 5 (Bảng `tab:checks` mới), 6 (quy tắc kết luận sang IV-C), 7, 8 (mốc so sánh), 9 (build đủ 6 format, không lỗi tham chiếu), 10. Thân bài `en/`: 7.825 → 6.872 từ; số trang IEEE không đổi (vi 11, en 12).
Còn lại: chọn phân tích chính cho RQ1 (cần nhóm quyết, xem `EXPERIMENT_TODO_v1.md` mục 2); `en/tables/table9-tv2-delta-systems.tex` chỉ có ở `en/`; giữ `6-organization.tex` vì hướng dẫn IT5440 mục III.2 yêu cầu; cắt tới ngân sách 4 trang trong `content/README.md` cần bỏ bảng/hình hoặc chuyển sang appendix.

## Tóm tắt

- **Làm đầu tiên:** mục 1 (thuật ngữ), vì mọi mục sau đều viết lại câu và phải dùng tên đã chốt.
- **Cắt nhiều chữ nhất:** mục 2 (Abstract), 3 (RQ1), 5 (III-F). Ước lượng tổng giảm khoảng 1.500–2.000 từ.
- **Không đổi nội dung khoa học:** chi tiết bị cắt chuyển sang appendix, datasheet hoặc README của artifact, không bị xoá.

| # | Việc | Ưu tiên | Tệp chính | Giảm (từ) |
|---|---|---|---|---|
| 1 | Thống nhất thuật ngữ | P0 | toàn bài, `README.md` (glossary) | ~0 |
| 2 | Rút gọn Abstract, thêm kết quả RQ3 | P0 | `sections/00-abstract.tex` | ~250 |
| 3 | Tái cấu trúc RQ1, chọn một phân tích chính | P0 | `sections/05-evaluation/1-rq1-effectiveness.tex` | ~400 |
| 4 | Bỏ số liệu lặp giữa các mục | P0 | III-D, III-E, V-A..C, VI, VII | ~300 |
| 5 | III-F: bốn tiêu chí kiểm định thành bảng; định dạng gói sang datasheet | P1 | `sections/03-benchmark/6-quality-and-format.tex` | ~500 |
| 6 | Gọn Introduction | P1 | `sections/01-introduction/*` | ~200 |
| 7 | Tách câu quá dài | P1 | xem danh sách | ~100 |
| 8 | Sửa chỗ không nhất quán nhỏ | P2 | IV-A, V-0 | ~0 |
| 9 | Kiểm tra lại sau khi sửa | P0 | – | – |
| 10 | Dùng list và bảng đúng chỗ | P1 | II-B, III-F, IV-C, I, VI-A | ~50 |

---

## 1. Thống nhất thuật ngữ (P0)

- [ ] **system / package**: dùng *system* khi nói kết quả (RQ1–RQ3, Threats), *package* chỉ khi nói dữ liệu (Section III). Hiện "11 packages" và "11 systems" lẫn lộn trong V-A, V-B, IV-B.
- [ ] **criterion / measure**: định nghĩa một lần ở II-B (criterion = ý tưởng, measure = cách tính cụ thể), sau đó giữ nhất quán.
- [ ] **Tên MC**: chọn một dạng (đề xuất `MC$_{line}$`, `MC$_{branch}$`); bỏ `\texttt{MC\_line}` và "line-level MC" trong văn bản (RQ1 cross-check, RQ3, Threats, tv2 macros).
- [ ] **Tên ground truth**: thay identifier code (`MS_mt_rel_strict`, `MS_mt_rel`, `MS_mt_min`) bằng tên ngắn, ví dụ MS, MS$^{+crash}$, MS$_{min}$; tên code chỉ để trong artifact/REGISTRY.
- [ ] **Phân tích thứ hai**: chọn một tên ("cross-check analysis" hoặc "independent analysis") và dùng ở RQ1, RQ2, RQ3, Threats, Setup.
- [ ] Cập nhật glossary trong `content/README.md`.

## 2. Rút gọn Abstract (P0)

Hiện 454 từ; IEEE thường 150–250. Bố cục đề xuất: bối cảnh + gap (2 câu) → MTEval (2 câu) → RQ1–RQ3 (3 câu) → link.

- [ ] Bỏ câu về Mull/68 mutant, pipeline 6 bước, bốn tiêu chí kiểm định và ngoặc "MC and MS of Z3" (đã có ở Section III).
- [ ] Gộp câu "framework compares seven measures from five groups, taken from six published works" thành một mệnh đề ngắn.
- [ ] **Thêm một câu kết quả RQ3** (hiện abstract không có): không đặc trưng nào đã kiểm tra giải thích được khác biệt giữa các hệ thống.
- [ ] Mục tiêu: ≤ 250 từ.

## 3. Tái cấu trúc RQ1 (P0)

Hiện 972 từ, trình bày hai phân tích (Bảng IV và Bảng V) chồng lên nhau; người đọc khó biết đâu là kết quả chính. Phụ thuộc `EXPERIMENT_TODO_v1.md` mục 2.

- [ ] Chốt phân tích nào là chính, phân tích kia chỉ là kiểm tra độ bền (1 đoạn ngắn).
- [ ] Tách đoạn đầu thành 3 đoạn: (a) xếp hạng pooled, (b) không measure nào qua Holm và lý do (power), (c) partial τ.
- [ ] Nhóm distance (Cao) và input diversity thành một đoạn riêng, ngắn.
- [ ] Chuyển đoạn "Table IV versus Table V" (phân rã chênh lệch: tcas, Dirichlet, estimator, "remaining 0.03") sang appendix hoặc artifact.
- [ ] Power/MDE và SE inflation: chỉ giữ ở **một** chỗ (đề xuất Threats → Conclusion validity), RQ1 chỉ tham chiếu.
- [ ] Đoạn MTcoverage: rút còn 1–2 câu.

## 4. Bỏ số liệu lặp (P0)

Mỗi số nêu đầy đủ ở một chỗ, chỗ khác tham chiếu `(Section~\ref{...})`.

| Thông tin | Đang có ở | Giữ ở |
|---|---|---|
| I² = 75–88%; MC$_{line}$ 0.43 replace / 0.39 DuckDB / −0.10 tot_info | RQ1, RQ3, Conclusion | RQ1 (RQ3 chỉ tham chiếu) |
| Crash-only kills 23% / 35% | III-E, Threats (construct), Guidelines | III-E |
| tcas: 93% cặp có hai phía cùng dòng | III-D, RQ2, RQ3, III-F (warnings) | III-D |
| Mutant không được reach → mẫu số MS | III-E, IV-C, Threats | IV-C |
| "seven measures from five groups, six works" | Abstract, Intro, II-B, Setup | II-B |
| Power/MDE, SE ×2/×3 | RQ1, Threats | Threats |
| Kiểm chứng cài đặt measure (unit test, Cao manuscript) | IV-C, Threats (internal) | Threats |

- [ ] Sửa theo bảng trên.

## 5. III-F Checking and packaging (P1)

Hiện 1.104 từ, đoạn dài nhất; mỗi tiêu chí (1)–(4) là một câu hơn 100 từ.

- [ ] Tạo bảng mới (ví dụ `tables/table-checks.tex`, hiện **chưa có**) với cột: tiêu chí, ngưỡng, kết quả, ngoại lệ. Số lấy từ comment đầu tệp và `code/experiments/`.
- [ ] Văn bản còn 3–4 câu: vì sao cần bốn tiêu chí, kết quả chung, ngoại lệ chính (Z3, NoREC).
- [ ] Danh sách tệp (`pairs.json`, `clean.json`, `elements.npz`, …), giấy phép, cách thêm hệ thống → rút còn 1–2 câu, chi tiết để ở datasheet/schema.

## 6. Gọn Introduction (P1)

- [ ] Đoạn decision rules trong `4-research-questions.tex` dùng Δτ, τ_b trước khi định nghĩa → chuyển xuống IV-C (Inference), Intro giữ một câu.
- [ ] Bỏ câu "controlled, falsifiable experiment" (giọng báo cáo môn học) hoặc chuyển sang `report/`.
- [ ] Đoạn 2 (`2-limitations.tex`) trùng ý với II-C: Intro chỉ giữ câu khẳng định gap và hệ quả chính, chi tiết artifact để II-C.
- [ ] Cân nhắc bỏ `6-organization.tex` nếu thiếu trang.

## 7. Tách câu quá dài (P1)

- [ ] `03-benchmark/3-mrs-and-pairs.tex`: câu về MR của grep (Xie + Cao, cách sinh cặp).
- [ ] `03-benchmark/3-mrs-and-pairs.tex`: câu mô tả NoREC/TLP.
- [ ] `04-framework/3-metrics.tex`: câu cuối gộp chi phí tính toán và kiểm chứng measure → tách; phần kiểm chứng chuyển sang Threats (mục 4).
- [ ] `05-evaluation/1-rq1-effectiveness.tex`: câu về distance và diversity measures.
- [ ] `06-discussion/1-guidelines.tex`: gạch đầu dòng "Choosing a measure".
- [ ] Quy tắc chung: một câu ≤ 35 từ, một ý.

## 8. Chỗ không nhất quán nhỏ (P2)

- [ ] Setup ghi "3 baselines" nhưng IV-A mô tả "two reference points" (random, traditional coverage gồm \covline và \covbranch). Chọn một cách đếm.
- [ ] `en/tables/table9-tv2-delta-systems.tex` có trong `en/` nhưng không có trong `vi/`: kiểm tra có dùng không, đồng bộ hoặc xoá.

## 9. Kiểm tra sau khi sửa (P0)

- [ ] Không số liệu nào thay đổi: so `git diff` các con số với bản trước.
- [ ] `vi/` và `en/` cùng cấu trúc tệp, cùng nội dung.
- [ ] Build cả 6 format (`ieee/vi`, `ieee/en`, `acm/en`, `lncs/en`, `elsevier/en`, `arxiv/en`) bằng `./build-pdf.sh`; không có `??` tham chiếu.
- [ ] Đếm lại số từ và số trang so với giới hạn của venue.

## 10. Dùng list và bảng đúng chỗ (P1)

Quy tắc: chỉ dùng list khi có ≥ 3 mục song song, mỗi mục ≤ 2 câu; mục dài hơn thì viết đoạn có tiêu đề in nghiêng hoặc làm bảng. Không dùng list trong Abstract, phần kết quả RQ1–RQ3 (cần từ nối "vì… nên…") và Threats (giữ tiêu đề in nghiêng đầu đoạn).

- [ ] II-B: 5 nhóm criterion → danh sách mô tả (`description`), mỗi nhóm 1–2 câu.
- [ ] III-F: 4 tiêu chí kiểm định → bảng (trùng mục 5).
- [ ] IV-C: decision rules của RQ1–RQ3 (chuyển từ Intro, mục 6) → list 3 dòng.
- [ ] Intro, Contributions: mỗi item ≤ 2 câu.
- [ ] VI-A Practical Recommendations: mỗi item ≤ 2 câu, bỏ số liệu lặp.
