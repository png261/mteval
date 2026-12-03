# Kiểm tra độ vững của kết quả trước bias của tập mutant (03/12/2026)

Người làm: Trang (nhóm 1). Script: `experiments/robustness_mutant_bias.py`.
Dữ liệu: các gói MTEval v1 trên Zenodo (deposit 24424157, bản nháp), tải ngày 03/12/2026, md5 khớp với Zenodo.

Phạm vi: 7 chương trình SIR, grep, SQLite và Z3, tổng cộng 10 gói. Mục 4 và 5 nói về SIR và grep; mục 6 nói về hệ lớn và kết quả gộp.
DuckDB chưa có vì tải gói bị lỗi. CVC4 không có kill nào nên không đưa vào.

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
- grep trong gói v1 chỉ có 1 lỗi cài tay (`FAULTY_F_DG_1`) và lỗi này không bị phát hiện. Trong khi đó báo cáo kiểm chứng ghi 6/10. **Cần hỏi Chi** vì sao gói chỉ có 1 lỗi.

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
2. **Bias về toán tử (G3, G4) gần như không ảnh hưởng.** τ chỉ thay đổi tối đa 0,02, và hiệu mc_line − line giữ nguyên khoảng +0,02. Tức là việc `replace_scalar_call` và `assign_const` chiếm đa số **không làm đổi kết luận**.
3. **Mutant dư thừa (G2) làm đổi kết luận.** Ưu thế của mc_line so với line biến mất ở D1 (từ +0,150 xuống −0,004). Ở D2, ưu thế này **đảo chiều và có ý nghĩa** (−0,054, CI không chứa 0).
   Ưu thế của mc_line đến gần như hoàn toàn từ replace và grep, là hai chương trình có nhiều mutant dư thừa. Ở replace, τ của mc_line giảm từ 0,55 xuống 0,23. Ở grep, từ 0,22 xuống 0,05.
4. **Thiết kế 10 suite (D1) chưa đủ mạnh.** Ngay với G0, hiệu mc_line − line có ý nghĩa ở D1 (+0,150) nhưng **không còn ý nghĩa** khi có 200 suite (D2: +0,024, CI chứa 0). Với chỉ 10 suite, line và func còn hay không đổi giữa các suite: func chỉ xác định được τ ở 7/27 ô.
5. **Lỗi cài tay (G6) không xác nhận ưu thế nào.** Mọi τ đều gần 0, nhưng mỗi chương trình chỉ có 0–38 lỗi bị phát hiện nên phép đo này yếu.
6. **Mọi τ đều nhỏ (≤ 0,2 khi lấy trung bình)**, vì các suite cùng cỡ. Đây là điều đã biết khi cố định cỡ suite (Inozemtseva & Holmes 2014; Chen et al., ASE 2020), không phải lỗi của dataset.

**Đề xuất cho paper (phần Protocol và Threats):**
- Báo cáo song song G0 và **G2 (subsuming)** cho mọi RQ. Kết luận nào đổi chiều khi chuyển sang G2 thì phải ghi rõ là không vững.
- Tăng số suite cho mỗi MR (ví dụ 200 suite lấy mẫu lại như D2), hoặc báo cáo D2 như một sensitivity analysis. 10 suite là quá ít để Kendall τ ổn định.
- Ghi vào Threats: chưa lọc mutant tương đương không ảnh hưởng τ (đã chứng minh qua G1); bias về toán tử đã được kiểm (G3, G4) và không làm đổi kết luận.
- Nên tính sẵn trường `subsuming` (true/false) cho từng mutant và đưa vào gói v1.1, để người dùng không phải tự tính.

## 6. Các hệ lớn (SQLite, Z3) và kết quả gộp 10 chương trình

DuckDB chưa có trong phân tích này: tải gói từ Zenodo (428 MB) liên tục bị đứt, nên sẽ bổ sung sau.

Kiểm tra Mức A: SQLite khớp 60/60 dòng `expected_metrics`, Z3 khớp 30/30 dòng. **Tính cả SIR và grep là 360/360 dòng, 0 chỗ lệch.**

| | SQLite | Z3 |
|---|---|---|
| Mutant chạy / bị kill / subsuming | 2.000 / 118 / 54 | 2.000 / 33 / 27 |
| Tập toán tử Mull | **`cxx_default`** | **`cxx_default`** |
| Họ toán tử trong mutant bị kill | relational 75, arithmetic 43 | relational 27, arithmetic 6 |
| Mutant có ô vừa kill vừa crash | **44** | 2 |
| τ mc_line / line (D2), G0 | +0,28 / +0,31 | **+0,20 / +0,10** |
| τ mc_line / line (D2), G2 subsuming | +0,17 / +0,19 | +0,20 / +0,11 |
| τ mc_line / line (D2), G5 bỏ crash | +0,22 / +0,24 | +0,20 / +0,10 |

Nhận xét:
- **Hai tầng dùng hai tập toán tử khác nhau.** SIR và grep dùng `cxx_all`, còn SQLite và Z3 dùng `cxx_default` (không có `replace_scalar_call` và `assign_const`). Vì vậy G3 và G4 không áp dụng cho hệ lớn. Quan trọng hơn: khi gộp kết quả giữa các tầng, ta đang gộp hai định nghĩa mutant khác nhau. Điều này phải ghi vào paper, hoặc hỏi Chi lý do chọn như vậy.
- **SQLite:**
  - Kill chồng crash **có ảnh hưởng**. Khi bỏ các ô kill trùng crash, τ của mọi độ đo giảm khoảng 0,07. Ở D1, mc_line − line = −0,055 [−0,116; −0,007]. Paper cần chốt rõ crash có tính là kill hay không.
  - Mutant dư thừa làm τ giảm từ khoảng 0,30 xuống 0,19, nhưng thứ tự các độ đo không đổi.
  - mc_line không hơn line: −0,029 [−0,063; −0,006] ở D2.
- **Z3:** mc_line hơn line rõ rệt, và ưu thế này **vững** với mọi ground truth, vì Z3 gần như không có mutant dư thừa (27/33 mutant bị kill là subsuming).
- Bug thật của SQLite (83 bug) không dùng được làm ground truth thứ hai, vì pool chỉ phát hiện được 1 bug.

**Gộp 10 chương trình: hiệu τ(mc_line) − τ(line) [CI 95%]**

| Ground truth | D1 (10 suite) | D2 (200 suite) |
|---|---|---|
| G0 `ms_all` (gốc) | +0,088 [−0,009; +0,190] | +0,021 [−0,042; +0,090] |
| G2 `ms_subsuming` | −0,003 [−0,128; +0,111] | −0,032 [−0,077; +0,011] |
| G3 `ms_no_dominant` | +0,076 [−0,050; +0,191] | +0,021 [−0,043; +0,096] |
| G4 `ms_op_balanced` | +0,061 [−0,030; +0,157] | +0,023 [−0,043; +0,094] |
| G5 `ms_no_crash` | +0,084 [−0,012; +0,184] | +0,024 [−0,038; +0,093] |

**τ trung bình khi gộp (D2):**

| Ground truth | line | branch | func (16 ô) | mc_line |
|---|---|---|---|---|
| G0 | +0,132 | +0,131 | +0,177 | **+0,168** |
| G2 subsuming | **+0,110** | +0,108 | +0,126 | +0,092 |
| G5 bỏ crash | +0,119 | +0,119 | +0,148 | +0,156 |

**Kết luận khi gộp:**
- Ở mức gộp, **không ground truth nào cho thấy mc_line hơn line một cách có ý nghĩa thống kê.** Mọi khoảng tin cậy đều chứa 0.
- Với G0, mc_line có τ trung bình cao nhất. Với G2, mc_line lại thấp nhất.
- Kết quả phụ thuộc mạnh vào từng chương trình. mc_line tốt ở replace, grep, tcas và Z3, nhưng ưu thế ở replace và grep chủ yếu đến từ mutant dư thừa. Ngược lại, mc_line không tốt ở tot_info, print_tokens và SQLite.
- Nếu paper muốn khẳng định "mc_line (MC) tốt hơn line coverage", thì **phải báo cáo theo từng chương trình và nêu điều kiện**, không thể kết luận chung.

## 7. Giới hạn của phân tích này

- Mới chỉ dùng 4 độ đo có sẵn trong `expected_metrics.json` (line, branch, func, mc_line). Các độ đo khác trong registry của mteval chưa chạy.
- Tập subsuming là tập **động**: tính trên các cặp hợp lệ có trong pool, nên phụ thuộc vào pool test.
- Cách chia họ toán tử ở G4 do nhóm tự đặt, theo tên toán tử của Mull (hàm `family()` trong script).

## Tái lập

```bash
# tải và giải nén các gói v1 vào <dir>, rồi:
.venv/bin/python -I experiments/robustness_mutant_bias.py <dir>/mteval_{tcas,totinfo,replace,schedule,schedule2,printtokens,printtokens2,grep,sqlite,z3}_v1 \
    --out runs/2026-12-03_robustness_mutant_bias
```

Kết quả có trong `summary.json` (các bảng tổng hợp, so sánh từng cặp, số liệu từng chương trình, kết quả kiểm tra `expected_metrics`) và `cells.jsonl` (τ của từng ô).
