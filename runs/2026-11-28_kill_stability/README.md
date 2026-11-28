# Đánh dấu ô kill không ổn định: chạy lại mỗi ô thêm 4 lần (28/11/2026)

Người chạy: Việt (nhóm 1). Tiếp nối `../2026-11-28_tcas_repro/` và `../2026-11-28_totinfo_replace_repro/`.

## Vì sao chạy

Khi tạo lại tot_info và replace, một phần ô kill lệch gói Zenodo vì kết quả **đổi giữa các lần chạy**:
* replace: mutant làm hỏng bộ nhớ, crash (SIGABRT) lúc có lúc không;
* tot_info m211: in ra một biến chưa được gán.

Câu hỏi 7 cho Chi là nên đánh dấu các ô này hay chỉ ghi vào `limitations`. Anh Việt giao cho mình chọn. Mình chọn **chạy
lại từng ô để đánh dấu**, và vẫn ghi vào `limitations`, vì:
1. có danh sách cụ thể để người dùng gói tự lọc;
2. không phải sửa gói chính thức;
3. đo được ô không ổn định ảnh hưởng tới mutation score (MS) bao nhiêu.

## Kết luận

* **tcas:** không có ô kill hay ô bản lỗi nào đổi kết quả qua 5 lần chạy.
* **tot_info:** chỉ 4 ô không ổn định, đều của m211. 3 ô lệch Zenodo của m211 đều nằm trong 4 ô này.
* **replace:**
  * 19.156 ô kill không ổn định (3,893%), nằm trong 60 mutant. Phần lớn là ô lúc crash lúc survived.
  * Ở 6 mutant, việc có bị giết hay không phụ thuộc vào các ô này: m17, m23, m26, m131, m223, m268.
  * 80,9% ô lệch Zenodo đã được đánh dấu. 19,1% còn lại đều nằm trong các mutant đã có ô không ổn định.
* **Lọc ở mức mutant cho kết quả trùng Zenodo hoàn toàn.** Bỏ mutant có ô không ổn định, rồi bỏ mutant có timeout,
  thì mọi mutant còn lại có kill, crash, timeout và cờ dừng giống hệt gói Zenodo:
  * tcas 87/87;
  * tot_info 218/218;
  * replace 202/202.
* **MS của 30 bộ test gốc** (3 MR × bộ 1–10), tính bằng kill ở mọi lần chạy so với kill của pipeline:
  * tcas và tot_info không đổi;
  * replace lệch tối đa 3,30 điểm %, trung bình 1,68 điểm %. Kendall τ_b giữa hai thứ hạng là 0,8746, tức thứ tự các
    bộ test có đổi.
* **Đối chứng:** chương trình gốc (`orig`, build giống các bản lỗi) không có ô nào đổi kết quả ở cả 3 chương trình. Vậy
  cách chạy lại ổn định; tính ngẫu nhiên do mutant hoặc bản lỗi gây ra.
* **Bản lỗi SIR:** chỉ replace v26 (113 ô) và v13 (2 ô) không ổn định. Số bản bị phát hiện không đổi.

## Cách làm

* Ô được chạy lại:
  * ô kill: mutant × cặp hợp lệ mà pipeline đã chạy (`reached`);
  * ô bản lỗi: bản lỗi SIR × cặp hợp lệ, cộng chương trình gốc `orig`.
* Mỗi ô chạy thêm 4 lần, đúng cách pipeline chạy (`scripts/kill_repeat.py`):
  * cùng image `dc_sqlite:latest`;
  * cùng file thực thi Mull và bản lỗi đã build ở lần tạo lại (`~/IT5440/mteval_repro/L1/sir_build`);
  * tcas chạy như `sir_tcas_pipeline.py`: stdout đọc vào bộ nhớ, T_SIDE 5 s, quan hệ O_a == O_b;
  * tot_info và replace chạy như `sir_pipeline.py`: stdout ghi ra file giới hạn 16 MB, cwd `/inputs`, T_SIDE 2 s,
    quan hệ kiểm bằng `sir_rel.check`.
* Mỗi ô có 5 kết quả: lần của pipeline + 4 lần chạy lại. Ký hiệu: K killed, S survived, C crash, T timeout. Ví dụ
  `SKKKK` là pipeline ra survived, 4 lần sau ra killed.
* Ô có từ 2 kết quả khác nhau trở lên là **không ổn định**.
* Ô mà pipeline ra timeout thì không chạy lại, vì mỗi lần mất tới 2 × T_SIDE. Các ô này được đếm riêng.
* Máy chạy: intekcom, 8 container song song, mỗi container 1 nhân và 2 GB RAM: tcas nhân 4–5, tot_info 6–7, replace
  8–11. Mỗi container chạy mất:
  * tcas: 42–44 phút;
  * tot_info: 48–51 phút;
  * replace: 53–83 phút.
* `scripts/stability_merge.py` gộp kết quả. Script kiểm tra file thô của pipeline khớp gói tạo lại ở mọi mutant, so với
  gói Zenodo, và tính lại MS khi chỉ tính kill ổn định.

## Kết quả

Bảng in bằng `python scripts/stability_table.py results`.

| Mục | tcas | tot_info | replace |
|---|---|---|---|
| Mutant đã chạy lại / tổng | 87 / 87 | 221 / 221 | 303 / 303 |
| Mutant có file thô khớp gói tạo lại (kill, crash, timeout) | 87 / 87 | 221 / 221 | 303 / 303 |
| Ô kill đã chạy lại | 201.947 | 248.380 | 492.083 |
| Ô timeout không chạy lại | 0 | 100 | 2.195 |
| **Ô kill không ổn định** | **0** (0,000%) | **4** (0,002%) | **19.156** (3,893%) |
| Mutant có ô không ổn định | 0 | 1 | 60 |
| Các kết quả gặp trong ô không ổn định | – | KS 4 | CS 14.177, KS 3.244, CK 1.437, CKS 186, KT 70, CT 18, CST 11, ST 10, CKST 2, CKT 1 |
| Mutant bị giết: theo pipeline / ở mọi lần chạy / ít nhất 1 lần | 49 / 49 / 49 | 88 / 88 / 88 | 124 / 120 / 126 |
| Mutant mà việc bị giết hay không phụ thuộc ô không ổn định | không có | không có | m17, m23, m26, m131, m223, m268 |
| Ô lệch với gói Zenodo / trong đó đã bị đánh dấu không ổn định | 0 / 0 (–) | 3 / 3 (100,0%) | 10.655 / 8.623 (80,9%) |
| MS của 30 bộ test gốc, chênh lớn nhất / trung bình (điểm %) | 0,00 / 0,00 | 0,00 / 0,00 | 3,30 / 1,68 |
| Kendall τ_b giữa thứ hạng MS (mọi kill so với kill ổn định) | 1,0000 | 1,0000 | 0,8746 |
| Bản lỗi SIR đã chạy lại | 41 | 23 | 32 |
| Ô bản lỗi: đã chạy lại / không ổn định | 167.362 / 0 | 33.557 / 0 | 95.904 / 115 |
| Bản lỗi có ô không ổn định | không có | không có | v13, v26 |
| Bản lỗi mà việc bị phát hiện hay không phụ thuộc ô không ổn định | không có | không có | không có |
| Chương trình gốc (đối chứng): ô chạy lại / không ổn định / kill | 4.082 / 0 / 0 | 1.459 / 0 / 0 | 2.997 / 0 / 0 |

Ghi chú:
* "Ô lệch với gói Zenodo" chỉ xét các mutant không bị dừng sau 50 timeout ở cả hai lần chạy. Với tot_info, m118 và
  m177 bị dừng ở lần tạo lại nên không được xét.
* "Kill ổn định" là ô ra K ở cả 5 lần.
* "Ít nhất 1 lần" tính cả các ô pipeline ra S hoặc C nhưng có một lần chạy lại ra K.
* Có 112 ô không ổn định trong đó có T (KT, CT, CST, ST, CKST, CKT), tức lúc timeout lúc không. Lý do là lúc chạy lại
  có 8 container cùng chạy, tải máy khác với lúc chạy pipeline.

## Lọc ở mức mutant

`scripts/mutant_filter.py` chia mutant thành 3 nhóm theo thứ tự:
1. mutant có ô không ổn định;
2. mutant không có ô không ổn định nhưng có timeout, ở gói tạo lại hoặc ở gói Zenodo (timeout phụ thuộc tốc độ máy và
   không được chạy lại);
3. các mutant còn lại.

Sau đó so từng mutant với gói Zenodo: tập ô kill, ô crash, ô timeout và cờ `aborted_after_timeouts`.

| Mục | tcas | tot_info | replace |
|---|---|---|---|
| Mutant / trùng Zenodo (kill, crash, timeout, cờ dừng) | 87 / 87 | 221 / 218 | 303 / 213 |
| 1. Có ô không ổn định: số mutant / trùng Zenodo | 0 / 0 | 1 / 0 | 60 / 6 |
| 2. Không có ô không ổn định nhưng có timeout (ở gói tạo lại hoặc gói Zenodo) | 0 / 0 | 2 / 0 | 41 / 5 |
| **3. Còn lại: số mutant / trùng Zenodo** | 87 / 87 | 218 / 218 | 202 / 202 |
| Nhóm 3, mutant bị giết: gói tạo lại / gói Zenodo | 49 / 49 | 86 / 86 | 62 / 62 |
| Nhóm 1, mutant bị giết: gói tạo lại / gói Zenodo | 0 / 0 | 1 / 1 | 51 / 48 |

* **Nhóm 3 là phần tái lập được: trùng Zenodo 100% ở cả ba chương trình.**
* Cái giá phải trả là ở replace, nhóm 3 chỉ còn 202/303 mutant và 62 mutant bị giết. Nhóm 1 chứa 51 mutant bị giết.
* Con số 213/303 ở dòng đầu so cả crash và timeout, nên chặt hơn con số 247/303 trong
  `../2026-11-28_totinfo_replace_repro/`, vốn chỉ so ô kill.

## Ô lệch Zenodo chưa bị đánh dấu (replace)

Theo `results/unflagged_vs_zenodo_replace.json`, có 2.032 ô lệch mà cả 5 lần chạy trên intekcom ra cùng một kết quả:
* chủ yếu là Zenodo `survived`, ở đây `crash` (1.777 ô); tiếp đến `killed` → `crash` (138) và `killed` → `survived`
  (96);
* **tất cả nằm trong 37 mutant đã có ô không ổn định**;
* trong các mutant không bị dừng sau 50 timeout, không mutant nào lệch Zenodo mà lại không có ô không ổn định.

Giải thích hợp lý nhất: ô crash với xác suất cao có thể crash cả 5 lần ở đây, nhưng không crash ở lần chạy của Zenodo.
Ví dụ, lần chẩn đoán trước cho thấy m281 cặp 10 crash 18/20 lần. Vì vậy 5 lần chạy chưa đủ để tìm hết ô ngẫu nhiên.
Nhưng trên dữ liệu này, 5 lần đã đủ để tìm ra mọi **mutant** có ô lệch Zenodo. Đó là lý do nên lọc ở mức mutant.

## Giới hạn

* 5 lần chạy không chứng minh được một ô là ổn định. Ô hiếm khi đổi kết quả vẫn có thể bị bỏ sót.
* Ô timeout không chạy lại: tot_info 100 ô, replace 2.195 ô. Việc timeout phụ thuộc tốc độ máy được xử lý bằng nhóm 2
  của bảng lọc, chứ không được đo trực tiếp.
* Chỉ chạy trên một máy (intekcom). Ô ổn định ở đây có thể ra kết quả khác trên máy khác: đó chính là 2.032 ô ở mục
  trên.

## Đề xuất cho nhóm

1. **Không sửa gói chính thức.** Phát hành kèm file đánh dấu: `per_mutant_unstable` và `per_fault_unstable` trong
   `results/stability_<prog>.json`, mã mutant và mã cặp theo gói.
2. **Ghi vào `limitations` của gói:**
   * số ô và số mutant không ổn định;
   * cách đo (5 lần, cùng một máy);
   * kết quả timeout phụ thuộc máy.
3. **Khi tính độ đo (nhóm 2), chạy hai lần và báo cả hai kết quả:**
   * (a) trên gói đầy đủ;
   * (b) trên nhóm 3 của bảng lọc: tcas 87, tot_info 218, replace 202 mutant. Danh sách mã mutant nằm ở `rest.ids`
     trong `results/mutant_filter_<prog>.json`.

   Kết luận nào chỉ đúng ở (a) thì cần ghi chú.
4. Thay mẫu `kill_stability` 200 ô của gói 1.1.1 bằng kết quả chạy lại toàn bộ này, hoặc ghi rõ mẫu đó không phát hiện
   được ô ngẫu nhiên tập trung ở vài mutant.

## Lệnh đã chạy

Trên intekcom, trong `~/IT5440/mteval_repro`:

```bash
bash notes/run_stability.sh 4   # 8 container dc_sqlite:latest; mỗi container: kill_repeat.py MODE DIR 4 i n OUT
# gộp, trong image evalpy (Python 3.12 + scipy):
docker run --rm --network none -u "$U" -v "$R:$R" --entrypoint python3 evalpy:latest \
  $R/notes/stability_merge.py $R/stability/<prog> <RAW> <gói tạo lại> <gói Zenodo> $R/stability/stability_<prog>.json
#   RAW:          tcas L1/sir_build/out/tcas_xie, tot_info L1/sir_build/pairs/totinfo_xie, replace L1/sir_build/pairs/replace_xie
#   gói tạo lại:  tcas pkg/L1b/final/mteval_tcas_v1 (cxx_default, như gói Zenodo), còn lại pkg/L1/<prog>/final/mteval_<prog>_v1
#   gói Zenodo:   ref/checkA/, ref/checkA_totinfo/, ref/checkA_replace/
# tương tự: unflagged_vs_zenodo.py (replace), mutant_filter.py (cả ba)
python scripts/stability_table.py results   # in hai bảng của README
```

## Các file

| File | Nội dung |
|---|---|
| `results/stability_<prog>.json` | Kết quả gộp: số ô, ô không ổn định, so với Zenodo, MS, danh sách từng ô (`per_mutant_unstable`: mã mutant → {mã cặp: chuỗi 5 kết quả}) |
| `results/mutant_filter_<prog>.json` | Lọc ở mức mutant và so với Zenodo. Mỗi nhóm có danh sách mã mutant (`ids`) và các mutant lệch Zenodo (`differing`) |
| `results/unflagged_vs_zenodo_replace.json` | Ô lệch Zenodo chưa bị đánh dấu, theo mutant và theo kiểu lệch |
| `results/raw/<prog>/shard<i>.jsonl` | Dữ liệu thô: mỗi dòng là một mutant hoặc một bản lỗi. Mã cặp ở đây là mã của pipeline, chưa đổi sang mã của gói |
| `logs/<prog>_shard<i>.log` | Log của từng container |
| `scripts/` | `kill_repeat.py`, `run_stability.sh`, `stability_merge.py`, `unflagged_vs_zenodo.py`, `mutant_filter.py`, `stability_table.py` |
| `SHA256SUMS` | `sha256sum -c SHA256SUMS` (mọi file trong thư mục này, trừ README) |
