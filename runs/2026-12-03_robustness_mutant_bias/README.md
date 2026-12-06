# Kiểm tra độ vững của kết quả trước bias của tập mutant (03/12/2026)

Người làm: Trang (nhóm 1). Script: `experiments/robustness_mutant_bias.py`.
Dữ liệu: các gói MTEval v1 trên Zenodo (deposit 24424157, bản nháp), md5 khớp với Zenodo. Tải lần đầu ngày 03/12/2026 và tải lại ngày 06/12/2026 để kiểm chứng.
Giữa hai lần tải, chỉ gói Z3 thay đổi: bản gói 1.2.0 dùng toàn bộ 6.628 mutant thay cho mẫu 2.000. `summary.json` và `cells.jsonl` là kết quả của lần chạy ngày 06/12. Phần kiểm chứng nằm ở mục 8.

Phạm vi: 7 chương trình SIR, grep, SQLite, DuckDB và Z3, tổng cộng 11 gói. Mục 3 đến 5 nói về SIR và grep; mục 6 nói về hệ lớn và kết quả gộp.
CVC4 không có kill nào nên không đưa vào.

## 1. Câu hỏi

Ground truth của MTEval là mutation score (MS) tính trên mutant do Mull sinh ra. Báo cáo kiểm chứng ngày 27/11 đã chỉ ra rằng nhãn kill là đúng.
Tuy vậy, tập mutant có ba nguồn bias có thể làm sai thứ hạng các độ đo adequacy:

1. **Mutant tương đương** chưa được lọc: trường `equivalent` đang là null.
2. **Mutant dư thừa (subsumed)**: nhiều mutant bị kill bởi cùng một nhóm cặp test, hoặc bởi một nhóm lớn hơn của mutant khác. Theo Papadakis et al. (ISSTA 2016), nhóm này làm tương quan bị thổi phồng.
3. **Phân bố toán tử bị lệch**: hai toán tử của Mull là `cxx_replace_scalar_call` và `cxx_assign_const` chiếm 31–69% số mutant bị kill.

Câu hỏi đặt ra: **nếu đổi ground truth để loại từng bias, kết luận "độ đo nào tốt hơn" có còn giữ không?**

## 2. Cách làm

**Bước 0: kiểm tra Mức A.** Từ các file gốc trong gói (`elements.npz`, `mutants_all.json`, `clean.json`), tính lại toàn bộ `expected_metrics.json` gồm line, branch, func, mc_line, killed và ms.
Kết quả: **270/270 dòng khớp tuyệt đối với gói, 0 chỗ lệch.** Như vậy Mức A đạt với 8 gói này, trên một máy khác máy đã sinh ra gói.

**Các phiên bản ground truth** (cùng một kill matrix, chỉ khác tập mutant hoặc cách tính):

| Mã | Ground truth | Loại bias nào |
|---|---|---|
| G0 | `ms_all`: số mutant bị kill / toàn bộ run set. **Đây là bản đang công bố** | (gốc) |
| G1 | `ms_killable`: mẫu số chỉ gồm mutant bị ít nhất một cặp kill (Inozemtseva & Holmes, ICSE 2014) | mutant tương đương |
| G2 | `ms_subsuming`: MS trên tập mutant subsuming động (Ammann et al., ICST 2014). Bỏ mutant có kill set trùng nhau hoặc chứa kill set của mutant khác | mutant dư thừa |
| G3 | `ms_no_dominant`: bỏ `cxx_replace_scalar_call` và `cxx_assign_const` | toán tử trội |
| G4 | `ms_op_balanced`: lấy trung bình MS của 5 họ toán tử (call, constant, relational, arithmetic, logical), mỗi họ nặng như nhau | lệch toán tử |
| G5 | `ms_no_crash`: bỏ các ô vừa kill vừa crash | kill chồng crash |
| G6 | `faults`: tỷ lệ lỗi cài tay SIR bị phát hiện | thay mutant bằng lỗi "thật" |
| G7 | `ms_random`: mutant bị kill chọn ngẫu nhiên, cùng số lượng với G2 | đối chứng của G2 |

**Hai thiết kế suite:**
- **D1, bản công bố:** 10 suite của mỗi MR, đúng như trong gói. Đây là thiết kế mà paper đang dùng.
- **D2, lấy mẫu lại:** 200 suite cho mỗi MR, cùng cỡ với D1, rút ngẫu nhiên không lặp từ các cặp hợp lệ của MR đó. Seed được băm từ `robustness:<subject>:<mr>`. D2 có độ mạnh thống kê lớn hơn, dùng để xem kết quả của D1 có phải do chỉ có 10 suite hay không.

**Đại lượng đo:**
- Trong mỗi MR, tính Kendall τ-b giữa độ đo và ground truth qua các suite. Nếu độ đo hoặc ground truth không đổi giữa các suite thì τ không xác định và ô đó bị bỏ.
- Lấy trung bình các ô, kèm khoảng tin cậy 95% bằng bootstrap percentile (2.000 lần lấy mẫu; với phép so sánh từng cặp là 5.000 lần).
- Để biết thứ hạng có đổi không, tính hiệu τ(mc_line) − τ(line) và τ(mc_line) − τ(branch) trên cùng một ô (paired).

Kiểm tra cài đặt: tập mutant subsuming tính bằng ma trận bit cho kết quả trùng với cách tính brute-force bằng tập hợp Python trên tcas, replace, totinfo và grep.

## 3. Số liệu tập mutant

| Chương trình | Cặp hợp lệ | Mutant chạy | Bị kill | Subsuming | % toán tử trội (trong mutant bị kill) | Lỗi cài tay bị phát hiện |
|---|---|---|---|---|---|---|
| tcas | 4.082 | 87 | 49 | 36 (73%) | 63% | 38/41 |
| tot_info | 1.459 | 221 | 89 | 15 (17%) | 30% | 11/23 |
| replace | 2.997 | 303 | 121 | 58 (48%) | 55% | 7/32 |
| schedule | 5.551 | 83 | 49 | 22 (45%) | 43% | 5/9 |
| schedule2 | 5.936 | 124 | 42 | 19 (45%) | 45% | 5/10 |
| print_tokens | 6.384 | 158 | 72 | 34 (47%) | 69% | 3/7 |
| print_tokens2 | 6.067 | 157 | 64 | 16 (25%) | 41% | 6/10 |
| grep | 3.000 | 1.586 | 368 | 53 (14%) | 40% | 0/1 |

Nhận xét:
- **Mutant dư thừa rất nhiều.** Chỉ 14–73% số mutant bị kill là subsuming. Ở grep, 368 mutant bị kill nhưng chỉ có 53 "lỗi khác nhau thật sự". Ở tot_info là 89 so với 15.
- Không có mutant nào ở SIR và grep vừa kill vừa crash, nên G5 cho kết quả giống hệt G0.
- grep có 1 lỗi cài tay (`FAULTY_F_DG_1`) và lỗi này không bị phát hiện (0/1), khớp với báo cáo kiểm chứng.

## 4. Kết quả: hai phiên bản

### 4.1 Phiên bản A: như đang công bố (G0, D1)

| Độ đo | τ trung bình [CI 95%] | Số ô xác định |
|---|---|---|
| mc_line | **+0,196** [+0,08; +0,32] | 21/27 |
| line | +0,085 [−0,01; +0,19] | 19/27 |
| branch | +0,019 [−0,08; +0,13] | 22/27 |
| func | +0,260 [+0,12; +0,41] | **7/27** (không đủ để kết luận) |

So sánh từng cặp: τ(mc_line) − τ(line) = **+0,150 [+0,013; +0,282]**, và mc_line tốt hơn line ở 75% số ô.
Kết luận của phiên bản A: **mc_line tốt hơn line coverage**, và khác biệt có ý nghĩa thống kê.

### 4.2 Phiên bản B: sau khi kiểm độ vững

**Bảng τ trung bình theo từng ground truth (D2, 200 suite mỗi MR):**

| Ground truth | line | branch | mc_line |
|---|---|---|---|
| G0 `ms_all` (gốc) | +0,092 | +0,093 | **+0,132** |
| G1 `ms_killable` | +0,092 | +0,093 | +0,132 |
| G2 `ms_subsuming` | **+0,091** | +0,085 | +0,056 |
| G3 `ms_no_dominant` | +0,075 | +0,081 | +0,117 |
| G4 `ms_op_balanced` | +0,095 | +0,092 | +0,131 |
| G5 `ms_no_crash` | +0,092 | +0,093 | +0,132 |
| G6 `faults` | +0,032 | +0,064 | +0,045 |

**So sánh từng cặp τ(mc_line) − τ(line):**

| Ground truth | D1 (10 suite) | D2 (200 suite) |
|---|---|---|
| G0 `ms_all` | **+0,150** [+0,013; +0,282] | +0,024 [−0,064; +0,118] |
| G1 `ms_killable` | +0,150 [+0,016; +0,273] | +0,024 [−0,063; +0,120] |
| G2 `ms_subsuming` | −0,004 [−0,196; +0,158] | **−0,054 [−0,110; −0,003]** |
| G3 `ms_no_dominant` | +0,132 [−0,052; +0,288] | +0,024 [−0,063; +0,129] |
| G4 `ms_op_balanced` | +0,095 [−0,036; +0,225] | +0,023 [−0,066; +0,118] |
| G6 `faults` | +0,173 [−0,090; +0,424] | +0,001 [−0,053; +0,054] |

**τ theo từng chương trình (D2), mc_line / line:**

| Chương trình | G0 | G2 subsuming |
|---|---|---|
| tcas | +0,35 / – | +0,35 / – |
| tot_info | −0,02 / +0,23 | −0,01 / +0,23 |
| replace | **+0,55** / +0,04 | **+0,23** / +0,08 |
| schedule | +0,02 / +0,04 | +0,01 / +0,05 |
| schedule2 | +0,01 / −0,07 | −0,03 / −0,03 |
| print_tokens | +0,08 / +0,13 | +0,10 / +0,17 |
| print_tokens2 | +0,04 / +0,10 | −0,00 / +0,13 |
| grep | **+0,22** / +0,13 | **+0,05** / +0,05 |

("–": line coverage gần như bão hoà, giống nhau ở mọi suite nên τ không xác định.)

## 5. Kết luận

1. **G1 (mutant tương đương) không ảnh hưởng gì.** Kết quả này đúng như lý thuyết: đổi mẫu số chỉ nhân MS với một hằng số trong cùng chương trình, nên Kendall τ giữ nguyên. Vì vậy chưa lọc mutant tương đương **không làm sai thứ hạng**. Nó chỉ làm con số MS tuyệt đối thấp hơn thực tế.
2. **Bias về toán tử (G3, G4) gần như không ảnh hưởng.** Ở D2, τ chỉ thay đổi khoảng 0,02 (ở D1 tới khoảng 0,05), và hiệu mc_line − line giữ nguyên khoảng +0,02. Tức là việc `replace_scalar_call` và `assign_const` chiếm đa số **không làm đổi kết luận**.
3. **Chỉ dùng mutant subsuming (G2) làm đổi kết luận** (có đối chứng ở mục 6). Ưu thế của mc_line so với line biến mất ở D1 (từ +0,150 xuống −0,004). Ở D2 với seed của script, hiệu là −0,054 và CI vừa không chứa 0. Kiểm chứng ngày 06/12 với 5 seed khác cho hiệu từ −0,023 đến −0,052, và CI đều chứa 0 (mục 8). Vì vậy chỉ kết luận được rằng **mc_line không còn hơn line**, chưa đủ bằng chứng để nói line hơn mc_line.
   Ưu thế của mc_line đến gần như hoàn toàn từ replace và grep, là hai chương trình có nhiều mutant dư thừa. Ở replace, τ của mc_line giảm từ 0,55 xuống 0,23. Ở grep, từ 0,22 xuống 0,05.
4. **Thiết kế 10 suite (D1) chưa đủ mạnh.** Ngay với G0, hiệu mc_line − line có ý nghĩa ở D1 (+0,150) nhưng **không còn ý nghĩa** khi có 200 suite (D2: +0,024, CI chứa 0). Với chỉ 10 suite, line và func còn hay không đổi giữa các suite: func chỉ xác định được τ ở 7/27 ô.
5. **Lỗi cài tay (G6) không xác nhận ưu thế nào.** Mọi τ đều gần 0, nhưng mỗi chương trình chỉ có 0–38 lỗi bị phát hiện nên phép đo này yếu.
6. **Mọi τ đều nhỏ (≤ 0,2 khi lấy trung bình)**, vì các suite cùng cỡ. Đây là điều đã biết khi cố định cỡ suite (Inozemtseva & Holmes 2014; Chen et al., ASE 2020), không phải lỗi của dataset.

**Đề xuất cho paper (phần Protocol và Threats):**
- Báo cáo song song G0 và **G2 (subsuming)** cho mọi RQ. Kết luận nào đổi chiều khi chuyển sang G2 thì phải ghi rõ là không vững.
- Tăng số suite cho mỗi MR (ví dụ 200 suite lấy mẫu lại như D2), hoặc báo cáo D2 như một sensitivity analysis. 10 suite là quá ít để Kendall τ ổn định.
- Ghi vào Threats: chưa lọc mutant tương đương không ảnh hưởng τ (đã chứng minh qua G1); bias về toán tử đã được kiểm (G3, G4) và không làm đổi kết luận.
- Nên tính sẵn trường `subsuming` (true/false) cho từng mutant và đưa vào gói v1.1, để người dùng không phải tự tính.

## 6. Các hệ lớn (SQLite, DuckDB, Z3) và kết quả gộp 11 chương trình

Kiểm tra Mức A: SQLite khớp 60/60 dòng `expected_metrics`, DuckDB 60/60, Z3 30/30. **Tính cả SIR và grep là 420/420 dòng, 0 chỗ lệch.**

| | SQLite | DuckDB | Z3 |
|---|---|---|---|
| Mutant chạy / bị kill / subsuming | 2.000 / 118 / 54 | 1.995 / 125 / 39 | 6.628 / 125 / 44 |
| Họ toán tử trong mutant bị kill | relational 75, arithmetic 43 | relational 93, arithmetic 32 | relational 89, arithmetic 36 |
| Mutant có ô vừa kill vừa crash | 44 | 59 | 5 |
| τ mc_line / line (D2), G0 | +0,28 / +0,31 | +0,29 / +0,25 | +0,17 / +0,10 |
| τ mc_line / line (D2), G2 subsuming | +0,17 / +0,19 | +0,15 / +0,13 | +0,16 / +0,11 |
| τ mc_line / line (D2), G5 bỏ crash | +0,22 / +0,24 | +0,28 / +0,24 | +0,17 / +0,10 |

- **Hai tầng dùng hai tập toán tử Mull khác nhau.** SIR và grep dùng `cxx_all`; ba hệ lớn dùng `cxx_default`, không có `replace_scalar_call` và `assign_const`. Vì vậy G3 không có tác dụng ở hệ lớn, và khi gộp các tầng là đang gộp hai định nghĩa mutant. Cần ghi vào paper.
- **Kill chồng crash** làm τ ở SQLite giảm khoảng 0,06–0,08 khi bỏ các ô này; ở DuckDB và Z3 ảnh hưởng nhỏ (khoảng 0,01). Paper cần chốt crash có tính là kill hay không.
- Bug thật của SQLite không dùng được làm ground truth thứ hai, vì pool chỉ phát hiện 1/83 bug.

**Gộp 11 chương trình: hiệu τ(mc_line) − τ(line) [CI 95%]**

| Ground truth | D1 (10 suite) | D2 (200 suite) |
|---|---|---|
| G0 `ms_all` (gốc) | +0,090 [+0,000; +0,175] | +0,023 [−0,031; +0,082] |
| G2 `ms_subsuming` | −0,023 [−0,130; +0,072] | −0,028 [−0,065; +0,009] |
| G7 `ms_random` (đối chứng của G2) | +0,050 [−0,021; +0,125] | +0,018 [−0,030; +0,067] |
| G3 `ms_no_dominant` | +0,081 [−0,028; +0,181] | +0,023 [−0,032; +0,083] |
| G4 `ms_op_balanced` | +0,052 [−0,033; +0,138] | +0,024 [−0,030; +0,081] |
| G5 `ms_no_crash` | +0,092 [+0,002; +0,179] | +0,023 [−0,030; +0,079] |

**τ trung bình khi gộp (D2; số ô xác định khác nhau giữa các độ đo nên không so trực tiếp các cột):**

| Ground truth | line | branch | func | mc_line |
|---|---|---|---|---|
| G0 `ms_all` (gốc) | +0,150 | +0,148 | +0,192 | +0,185 |
| G2 `ms_subsuming` | +0,113 | +0,112 | +0,128 | +0,097 |
| G7 `ms_random` (đối chứng của G2) | +0,121 | +0,120 | +0,156 | +0,152 |
| G5 `ms_no_crash` | +0,138 | +0,137 | +0,170 | +0,173 |

**Kết luận khi gộp:** ở D2 (200 suite), không ground truth nào cho thấy mc_line khác line một cách có ý nghĩa thống kê; mọi khoảng tin cậy đều chứa 0. Ở D1, G0 và G5 có CI chạm hoặc vừa qua 0, nên cũng không đủ để kết luận. Kết quả phụ thuộc vào từng chương trình, nên paper cần báo cáo theo từng chương trình thay vì kết luận chung.

**Đối chứng cho G2.** Tập subsuming nhỏ hơn tập mutant bị kill, nên τ có thể giảm chỉ vì còn ít mutant. G7 lấy 30 tập ngẫu nhiên gồm các mutant bị kill, cùng cỡ với tập subsuming. Hiệu của (τ mc_line − τ line) giữa G2 và G7:

| | D1 | D2 |
|---|---|---|
| SIR và grep | −0,088 [−0,211; +0,034] | **−0,067 [−0,121; −0,025]** |
| 11 chương trình | −0,073 [−0,159; +0,008] | **−0,045 [−0,078; −0,018]** |

Ở D2, việc chọn mutant subsuming làm mc_line yếu đi nhiều hơn so với việc chỉ giảm số mutant. Ở D1 thì chưa đủ bằng chứng.

## 7. Giới hạn của phân tích này

- Mới chỉ dùng 4 độ đo có sẵn trong `expected_metrics.json` (line, branch, func, mc_line). Các độ đo khác trong registry của mteval chưa chạy.
- Tập subsuming là tập **động**: tính trên các cặp hợp lệ có trong pool, nên phụ thuộc vào pool test.
- Cách chia họ toán tử ở G4 do nhóm tự đặt, theo tên toán tử của Mull (hàm `family()` trong script).
- Phân tích tính lại từ kill matrix có sẵn trong gói, không chạy lại mutant.

## 8. Kiểm chứng lại (06/12/2026)

Mục đích: kiểm tra kết quả ở mục 4 đến 6 có tái lập được không, có phụ thuộc vào code của script không, và có phụ thuộc vào seed rút suite ở D2 không.

**Cách kiểm chứng:**
1. Tải lại 11 gói từ Zenodo (md5 khớp) và chạy lại `experiments/robustness_mutant_bias.py`.
2. Viết một script độc lập, `experiments/robustness_independent_check.py`. Script này không dùng code của script chính: tự đọc gói, tự tính độ phủ, tập mutant và Kendall τ-b. Ngoài hai tập mutant cũ, script tách riêng tập **chỉ bỏ mutant trùng hệt nhau** (kill set giống nhau). D2 được rút lại với **5 seed khác** seed của script chính (101, 202, 303, 404, 505). Kết quả nằm ở `independent_check.json`.

**Kết quả tái lập:**
- `expected_metrics`: 420/420 dòng khớp, 0 chỗ lệch.
- Với 10 gói không đổi, mọi giá trị τ trùng tuyệt đối với lần chạy ngày 03/12. Gói Z3 thay đổi trên Zenodo nên số liệu Z3 ở mục 6 đã được cập nhật.
- Script độc lập cho đúng số mutant (bị kill, subsuming) và đúng các hiệu ở D1: +0,150 với toàn bộ mutant và −0,004 với tập subsuming (SIR và grep).

**Ba mức bỏ mutant, D1 (10 suite), hiệu τ(mc_line) − τ(line):**

| Tập mutant | SIR và grep (16 ô) | 11 chương trình (31 ô) |
|---|---|---|
| Toàn bộ mutant bị kill | **+0,150** [+0,011; +0,280] | +0,090 [−0,000; +0,180] |
| Chỉ bỏ mutant trùng hệt nhau | +0,052 [−0,092; +0,192] | +0,028 [−0,063; +0,116] |
| Bỏ hết mutant dư thừa (subsuming) | −0,004 [−0,194; +0,155] | −0,023 [−0,129; +0,070] |

Số mutant còn lại ở grep là 368, 265 và 53; ở tot_info là 89, 46 và 15.

**D2 (200 suite mỗi MR) với 6 seed, SIR và grep (21 ô):**

| Seed | Toàn bộ mutant | Bỏ trùng hệt nhau | Subsuming | Subsuming − ngẫu nhiên cùng cỡ |
|---|---|---|---|---|
| script chính | +0,024 [−0,062; +0,114] | – | −0,054 [−0,107; −0,002] | **−0,067** [−0,119; −0,025] |
| 101 | +0,055 [−0,030; +0,148] | +0,011 | −0,023 [−0,080; +0,032] | **−0,071** [−0,123; −0,027] |
| 202 | +0,023 [−0,069; +0,115] | −0,019 | −0,052 [−0,119; +0,009] | **−0,066** [−0,116; −0,021] |
| 303 | +0,036 [−0,055; +0,133] | +0,001 | −0,027 [−0,095; +0,035] | **−0,062** [−0,107; −0,021] |
| 404 | +0,027 [−0,060; +0,121] | −0,009 | −0,033 [−0,103; +0,034] | **−0,058** [−0,103; −0,017] |
| 505 | +0,011 [−0,085; +0,109] | −0,028 | −0,051 [−0,124; +0,010] | **−0,068** [−0,117; −0,024] |

**D2 với 6 seed, gộp 11 chương trình (36 ô):**

| Seed | Toàn bộ mutant | Bỏ trùng hệt nhau | Subsuming | Subsuming − ngẫu nhiên cùng cỡ |
|---|---|---|---|---|
| script chính | +0,023 [−0,031; +0,082] | – | −0,028 [−0,065; +0,009] | **−0,045** [−0,078; −0,018] |
| 101 | +0,044 [−0,008; +0,101] | +0,016 | −0,007 [−0,043; +0,028] | **−0,045** [−0,078; −0,018] |
| 202 | +0,026 [−0,032; +0,084] | −0,000 | −0,024 [−0,065; +0,016] | **−0,043** [−0,075; −0,015] |
| 303 | +0,032 [−0,024; +0,093] | +0,009 | −0,007 [−0,049; +0,032] | **−0,038** [−0,068; −0,011] |
| 404 | +0,032 [−0,021; +0,089] | +0,007 | −0,013 [−0,056; +0,029] | **−0,042** [−0,070; −0,018] |
| 505 | +0,024 [−0,035; +0,086] | −0,002 | −0,017 [−0,063; +0,023] | **−0,040** [−0,073; −0,012] |

Khoảng tin cậy 95% tính bằng bootstrap percentile trên các ô. Script chính và script độc lập dùng seed bootstrap khác nhau, nên cận CI có thể lệch nhau ở chữ số thứ ba.

**Kết luận sau kiểm chứng:**
1. **Kết quả tái lập được** và không phụ thuộc vào code của script chính.
2. **Với 200 suite, MC không hơn line coverage một cách có ý nghĩa, kể cả khi dùng toàn bộ mutant.** Hiệu nằm trong khoảng +0,01 đến +0,06, và CI chứa 0 ở cả 6 seed. Ưu thế +0,150 chỉ có ý nghĩa ở thiết kế 10 suite.
3. **Bỏ mutant dư thừa làm ưu thế của MC mất đi, nhưng không đảo chiều một cách chắc chắn.** Với seed của script chính, CI vừa không chứa 0. Với cả 5 seed khác, CI đều chứa 0. Mục 5 đã được sửa theo kết quả này.
4. **Phép đối chứng là kết quả vững nhất.** Ở cả 6 seed và cả hai phạm vi, bỏ mutant dư thừa làm MC yếu đi hơn hẳn so với bỏ ngẫu nhiên cùng số mutant (khoảng −0,04 đến −0,07, CI không chứa 0). Vậy mức giảm không chỉ do còn ít mutant hơn: MC được lợi từ các mutant dư thừa.
5. **Chỉ bỏ mutant trùng hệt nhau là chưa đủ.** Ở D1, ưu thế giảm từ +0,150 còn +0,052 nhưng chưa về 0. Vì vậy trong báo cáo cần dùng đúng tên "mutant dư thừa" (trùng hệt hoặc bị mutant khác bao hàm), không gọi là "mutant trùng lặp".

## Tái lập

```bash
# tải và giải nén các gói v1 vào <dir>, rồi:
.venv/bin/python -I experiments/robustness_mutant_bias.py <dir>/mteval_{tcas,totinfo,replace,schedule,schedule2,printtokens,printtokens2,grep,sqlite,z3,duckdb}_v1 \
    --out runs/2026-12-03_robustness_mutant_bias

# kiểm chứng độc lập (mục 8), chạy trong thư mục chứa các gói đã giải nén:
OUT=independent_check.json SEEDS=101,202,303,404,505 \
    python -I experiments/robustness_independent_check.py mteval_{tcas,totinfo,replace,schedule,schedule2,printtokens,printtokens2,grep,sqlite,z3,duckdb}_v1
```

Kết quả có trong `summary.json` (các bảng tổng hợp, so sánh từng cặp, số liệu từng chương trình, kết quả kiểm tra `expected_metrics`) và `cells.jsonl` (τ của từng ô).
