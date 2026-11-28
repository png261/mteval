# Tái lập schedule, schedule2 và print_tokens từ đầu và so với gói trên Zenodo (28/11/2026)

Người chạy: Việt (nhóm 1). Cách làm như với tcas, tot_info, replace (`../2026-11-28_tcas_repro/`,
`../2026-11-28_totinfo_replace_repro/`), có 4 điểm khác:
* Code: nhánh `fix/audit-22-11`, commit **`17054f6`** (mới nhất ngày 28/11). So với `9409244`, commit này có thêm code
  đóng gói print_tokens (`be18dab`), `cov_corrupt` (`02891c5`) và metadata của bản 1.1.1 (`6c9af72`).
* Máy intekcom, image `dc_sqlite:latest` (image của bản phát hành). Mỗi chương trình chạy trên 1 nhân: schedule nhân
  13, schedule2 nhân 14, print_tokens nhân 15.
* schedule2 chạy thêm một lần (thư mục `L3b`, nhân 12) với `sir_gen.py` sửa lại tỉ lệ 1,00 (mục "schedule2").
* Kill của print_tokens được chia cho nhiều nhân (mục "print_tokens").

Gói mẫu là `mteval_schedule_v1.tar.gz`, `mteval_schedule2_v1.tar.gz`, `mteval_printtokens_v1.tar.gz` của bản nháp
Zenodo 24424157 (bản 1.1.1, md5 khớp Zenodo: `results/reference_zenodo_checksums.txt`). Sau đó mỗi ô kill và ô bản
lỗi được chạy thêm 4 lần, như `../2026-11-28_kill_stability/`.

## Kết luận

* **schedule tái lập được hoàn toàn từ source.**
  * 6.135/6.138 file trùng từng byte với gói Zenodo. 3 file còn lại (`subject_meta.json`, `README.md`,
    `MANIFEST.sha256`) chỉ khác vì thiếu mẫu `kill_stability`; code tạo mẫu này không có trong repo.
  * Kill trùng ở 83/83 mutant, 375.570/375.570 ô. Bản lỗi SIR trùng byte.
  * Chạy lại mỗi ô 5 lần: không ô nào đổi kết quả.
* **schedule2: code trong repo không tạo lại được gói Zenodo.**
  * `sir_gen.py` dùng tỉ lệ 0,999 cho MR1, MR2 của cả schedule2, nhưng gói Zenodo của schedule2 dùng 1,00. Kết quả:
    4.078 file follow-up khác, coverage khác ở 98 mảng, kill khác ở 6/124 mutant. MS_mt mẫu của audit là 0,2016 thay
    vì 0,2339.
  * Sửa 2 dòng của `sir_gen.py` về 1,00 thì 6.316/6.323 file trùng byte. Chỉ còn m120 và m123 lệch 127 ô kill
    (99,98% ô trùng). Chạy lại mỗi ô 5 lần: đúng 2 mutant này có ô không ổn định (287 ô killed ↔ survived), và bỏ
    chúng cùng 7 mutant có timeout thì 115/115 mutant còn lại trùng Zenodo.
* **print_tokens: dữ liệu đầu vào tái lập được; kill của gói thì không tạo lại được bằng code trong repo.**
  * Cặp test, follow-up, coverage, cặp hợp lệ và bản lỗi trùng byte (6.823/6.851 file trùng).
  * Kill của gói Zenodo được chạy bằng runner cũ trong gói chạy gửi chị Trang (stdout đọc vào bộ nhớ, không giới hạn);
    runner này không có trong repo, và `runtime.stdout_cap` của gói ghi sai.
  * Với code hiện tại: 135/158 mutant giống, 99,29% ô trùng. Phần lệch do giới hạn 16 MB (m2, m45, m69, m92, m98: ô
    timeout thành crash, và crash hay timeout còn tùy tải của máy) và ở 18 mutant không bị dừng, 17 trong số đó có ô
    ngẫu nhiên.
  * m45 một mình chạy 2 giờ 5 phút trên một nhân (runner cũ: 3 phút).
  * Chạy lại mỗi ô 5 lần: 6.163 ô không ổn định ở 20 mutant; bỏ chúng và các mutant có timeout thì 105/106 mutant còn
    lại trùng Zenodo (m82 lệch 1 ô).
* **Đóng gói lại tcas, tot_info, replace bằng `17054f6`:**
  * tcas có 138/141 file trùng byte; chỉ còn thiếu `kill_stability`.
  * tot_info và replace chỉ còn khác ở các mutant và bản lỗi đã giải thích, cùng các số đếm suy ra từ chúng.
  * Vậy code của bản 1.1.1 nay đã có trong repo, trừ phần `kill_stability`.
* **6 chỗ hướng dẫn thiếu hoặc sai mới** (16–21), quan trọng nhất là 16 (tỉ lệ của schedule2), 17 (runner của
  print_tokens) và 18 (`kill_stability`).

## Cách làm

1. **Mã nguồn SIR:** 3 file `schedule_2.0.tar.gz`, `schedule2_2.0.tar.gz`, `printtokens_2.0.tar.gz`, khớp
   `sir/SIR_MIRROR_SHA256SUMS`, giải nén vào `~/IT5440/mteval_repro/L3/sir_mirror/x/<prog>`.
2. **Chạy pipeline:** `scripts/run_sir_level3.sh <prog> dc_sqlite:latest <nhân>`, với các script của
   `factory/release_v1/sir` ở `17054f6`:
   * sinh cặp bằng `sir_gen.py`, seed mặc định `20261124`;
   * chương trình gốc để sinh cặp: schedule build bằng `gcc -w -O0` (như `run_schedule_r0999.sh`), schedule2 và
     print_tokens bằng `gcc -std=gnu89 -w -O0` (như `faultmatrix.py`);
   * `sir_pipeline.py` các bước build, list, cov, clean, kill với `T_SIDE=2`, `MAX_TO=50`, `MULL_CFG=mull_all.yml`
     (như `run_sir_prog.sh`), rồi bước faults (như `run_faults.sh`).
3. **Đóng gói:** `scripts/pack_sir2.sh`: `sir_pack.py` → `pack_release.py` → `to_schema_v1.py` (và `--check`) → `tar`,
   trong image `evalpy`.
4. **Kiểm tra và so sánh:** `scripts/post_sir3.sh`: `check_package.py` (mức A), so từng file với gói Zenodo
   (`compare_packages.py`), so kill từng mutant (`kill_diff.py`) và từng ô (`cell_agreement.py`), so
   `subject_meta.json` (`meta_diff.py`), `mteval dataset audit` cho cả hai gói.
5. **Chạy lại mỗi ô thêm 4 lần:** `scripts/run_stability3.sh` (dùng `kill_repeat.py` của
   `../2026-11-28_kill_stability/`), gộp bằng `scripts/stab_post3.sh`.

## Kết quả

Bảng in bằng `python scripts/tables3.py results schedule::schedule "schedule2::schedule2 (code repo, 0,999)"
"schedule2:_r100:schedule2 (tỉ lệ 1,00)" printtokens::print_tokens`. Mỗi ô ghi số của lần tạo lại; "(Zenodo x)" khi
gói Zenodo có số khác.

| Mục | schedule | schedule2 (code repo, 0,999) | schedule2 (tỉ lệ 1,00) | print_tokens |
|---|---|---|---|---|
| File trùng từng byte với gói Zenodo | 6.135 / 6.138 | 2.231 / 6.323 | 6.316 / 6.323 | 6.823 / 6.851 |
| Cặp test (MR1 / MR2 / MR3) | 6.033 (2.050 / 1.923 / 2.060); `pairs.json` trùng byte | 6.176 (2.106 / 1.972 / 2.098); `pairs.json` trùng byte | 6.176 (2.106 / 1.972 / 2.098); `pairs.json` trùng byte | 6.673 (2.550 / 1.212 / 2.911); `pairs.json` trùng byte |
| File follow-up `fu/` | trùng byte | **4.078 file khác** | trùng byte | trùng byte |
| Cặp hợp lệ / không hợp lệ | 5.551 / 482; trùng byte | 5.936 / 240; trùng byte | 5.936 / 240; trùng byte | 6.384 / 289; trùng byte |
| Coverage: dòng / nhánh / hàm; `elements.npz` | 159 / 66 / 18; trùng byte | 140 / 88 / 16; **98 mảng khác** | 140 / 88 / 16; trùng byte | 199 / 109 / 18; trùng byte |
| Mutant có kill, crash, timeout giống Zenodo | 83 / 83 | **118 / 124** | **122 / 124** | **135 / 158** |
| Ô (mutant × cặp được chạy tới) cùng kết quả, trừ mutant bị dừng sau 50 timeout | 375.570 / 375.570 (100,00%) | **648.132 / 649.893 (99,73%)** | **649.766 / 649.893 (99,98%)** | **418.808 / 421.796 (99,29%)** |
| Ô đổi kết quả (Zenodo → chạy lại) | – | K→S 1.580, S→K 181 | K→S 66, S→K 61 | S→C 1.215, C→S 1.212, K→S 283, S→K 278 |
| Mutant bị giết | 49 | 42 | 42 | 72 |
| Mutant có crash | 20 | 12 | 12 | 12 (Zenodo 8) |
| Mutant dừng sau 50 timeout | 6; cùng danh sách | 5; cùng danh sách | 5; cùng danh sách | 28; cùng danh sách |
| Ô kill | 18.083 | 12.477 (Zenodo 13.876) | 13.871 (Zenodo 13.876) | 59.893 (Zenodo 57.750) |
| Bản lỗi SIR phát hiện được | 5/9; cùng danh sách; `faults/` trùng byte | 5/10; cùng danh sách; ô kill khác ở v2, v7 | 5/10; cùng danh sách; `faults/` trùng byte | 3/7; cùng danh sách; `faults/` trùng byte |
| MS_mt mẫu của audit | 0,3494 | 0,2016 (Zenodo 0,2339) | 0,2339 | 0,2658 |
| `check_package.py` (manifest, schema, `expected_metrics`) | OK | OK | OK | OK |
| `mteval dataset audit` | 0 lỗi, 2 cảnh báo (B2, G7); giống hệt gói Zenodo | 0 lỗi, 1 cảnh báo (G7); cùng cảnh báo với gói Zenodo; số đo khác: `kill_cells`, `sample_metrics.MS_mt` | 0 lỗi, 1 cảnh báo (G7); cùng cảnh báo với gói Zenodo; số đo khác: `kill_cells` | 0 lỗi, 0 cảnh báo (–); cùng cảnh báo với gói Zenodo; số đo khác: `kill_cells` |

## Vì sao lệch

### schedule2: tỉ lệ 0,999 hay 1,00

* MR1 và MR2 của Xie et al. cho schedule và schedule2 thêm lệnh `4 1.00` (MR1) hoặc `2 i 1.00` (MR2) vào input.
* `sir_gen.py` (có trong repo từ `c33c72e`, ngày 27/11, không đổi tới `17054f6`) ghi `0.999` ở cả hai hàm `sch_mr1`,
  `sch_mr2` (dòng 53 và 62) và dùng hai hàm này cho **cả schedule lẫn schedule2** (dòng 278).
* Nhưng gói Zenodo của schedule2 dùng `1.00`: các file `fu/` của MR1 có dòng `4 1.00`, của MR2 có `2 <i> 1.00`;
  `deviations` của gói để trống. README của `factory/release_v1` (dòng 81–83) cũng ghi: chỉ schedule đổi sang 0,999,
  vì 1,00 trỏ quá cuối hàng đợi; "schedule2 clamps the index and is not affected". `run_schedule_r0999.sh` cho biết
  ngày 27/11 chỉ schedule được chạy lại với 0,999; dữ liệu tỉ lệ 1,00 cũ để ở `pairs/schedule_xie_r100_20261124`.
* Vậy schedule2 trên Zenodo được sinh bằng một bản `sir_gen.py` cũ hơn, không có trong repo. Bản đó có trong gói chạy
  gửi chị Trang (`~/goi_chay_sir_2prog_27-11/work/sir_build/scripts/sir_gen.py`, sửa lần cuối 24/11 06:14): nó khác
  bản trong repo đúng ở 2 dòng trên (`"4 1.00"`, `f"2 {p} 1.00"`), và chỉ khác bản đã sửa ở `L3b` ở phần chú thích.
  Chạy code trong repo thì ra một bộ dữ liệu schedule2 khác (cột "code repo, 0,999" ở bảng trên).
* Level B của Chi (`~/chi_levelB_sir/sir_build/pairs/schedule2_xie`) không phát hiện được chuyện này: `fu/` ở đó giống
  gói Zenodo, tức level B dùng lại follow-up có sẵn chứ không sinh lại. So với lần chạy ở đây,
  `results/rawcmp_levelB_vs_L3_schedule2.json` có 4.078 file `fu/` khác và coverage của 2.399 cặp khác.
* Sửa 2 dòng (`L3b/sir_build/scripts/sir_gen.py`: `"4 0.999"` → `"4 1.00"`, `f"2 {p} 0.999"` → `f"2 {p} 1.00"`) rồi
  chạy lại từ đầu (cột "tỉ lệ 1,00") thì 6.316/6.323 file trùng từng byte với gói Zenodo: mọi file `fu/`, coverage,
  cặp hợp lệ và bản lỗi đều trùng. Chỉ còn 2 mutant lệch, m120 và m123, tổng cộng 127 ô kill (99,98% ô trùng). Mục
  "Chạy lại mỗi ô 5 lần" xác nhận đây là ô ngẫu nhiên: m120 (`cxx_replace_scalar_call`) và m123 (`cxx_sub_to_add`),
  cùng ở dòng 92, có 203 và 84 ô đổi giữa killed và survived qua 5 lần chạy trên cùng máy.

### print_tokens: giới hạn stdout 16 MB

**Gói Zenodo được chạy bằng runner cũ, không có trong repo.**
* Coverage, clean và kill của print_tokens trong gói Zenodo lấy từ lần chạy của chị Trang trên intekcom ngày 27/11,
  18:18–21:28, nhân 9 (`~/goi_chay_sir_2prog_27-11`, `run_all.log`).
* Gói chạy đó mang `sir_pipeline.py` ngày 24/11: stdout của mỗi lần chạy được đọc vào bộ nhớ, không giới hạn.
* Mọi bản `sir_pipeline.py` trong repo (`c33c72e`, `01ed413`, `bf36424`, `02891c5`) đều ghi stdout ra file giới hạn
  16 MB. Lần chạy nào in quá 16 MB thì nhận SIGXFSZ và bị tính là **crash**.
* README của `factory/release_v1` (dòng 84–88) có ghi điều này: các gói chạy gửi cho thành viên mang code cũ; "the two
  versions differ only when a side writes more than 16 MB".
* Nhưng `runtime.stdout_cap` trong `subject_meta.json` của print_tokens ghi "none (16 MB for runs started after
  27/11/2026 06:15)". Lần chạy print_tokens bắt đầu 18:18 mà vẫn không có giới hạn. `deviations` của print_tokens cũng
  không nhắc tới chuyện này.

**m45 là mutant bị ảnh hưởng nặng nhất.** m45 (`cxx_eq_to_ne`, dòng 208) in liên tục khoảng 9 MB mỗi giây.
`scripts/diag_outcap.py` chạy 3 cặp đầu của 14 mutant mà gói Zenodo dừng sau 50 timeout (từ m45 trở đi), cộng m39
làm đối chứng, theo cả hai cách (`results/diag_outcap_printtokens.json`):
* **Runner cũ:** m45 in khoảng 18 MB trong 2 giây rồi bị timeout. Vì vậy nó bị dừng sau 50 timeout, mất khoảng 3 phút.
* **Code hiện tại:** m45 thường chạm 16 MB sau khoảng 1,8 giây và bị tính là crash; chỉ khi máy chạy chậm hơn một
  chút thì nó mới timeout trước. Vì vậy nó chạy rất lâu mới đủ 50 timeout: pipeline dừng nó ở cặp 2.034, sau 2 giờ 5
  phút trên một nhân, với 1.984 ô crash. Runner cũ dừng nó ở cặp 50, sau 3 phút.
* **13 mutant còn lại:** ở 3 cặp đầu, mỗi lần chạy cho cùng kết quả ở cả hai cách (timeout, crash hoặc chạy xong).
  Lần timeout nào cũng chỉ in 4–11 MB trong 2 giây, hoặc không in gì, nên không chạm giới hạn 16 MB.

**Vì m45 quá lâu, kill của print_tokens được chia cho nhiều nhân.** Code chạy và cờ không đổi:
1. Pipeline (`run_sir_level3.sh`, nhân 15) chạy m0–m44 như bình thường, rồi bắt đầu m45 lúc 21:29.
2. 112 mutant sau m45 chạy song song trên 5 nhân bằng `scripts/pt_kill_part.sh`, từ 22:15:
   * mỗi phần là đúng bước kill của `sir_pipeline.py`, cùng image và cùng cờ;
   * mỗi phần chạy trên một thư mục "view" (`scripts/make_view.py`) mà `mutants_all.json` chỉ liệt kê mutant của phần
     đó, còn `mutants/` là thư mục của pipeline, nên kết quả ghi thẳng vào chỗ pipeline đọc.
3. Lúc 22:45 pipeline mới tới cặp 1.248 của m45 (`scripts/kill_progress.py`), ước tính còn khoảng 5 giờ. Để khỏi phải chờ, m45 được chạy song song
   trên 11 nhân bằng `scripts/kill_split.py`, từ 22:54 tới 00:01:
   * script dùng chính các hàm `run()`, `sir_rel.check()` và `jd()` của `sir_pipeline.py`;
   * mỗi shard chạy một phần các cặp; `merge` ghép lại theo đúng thứ tự, qua đúng vòng lặp của `kill()` (kể cả dừng
     sau 50 timeout).
4. **Kiểm chứng `kill_split.py`:**
   * m0 chạy bằng 2 shard cho bản ghi trùng từng byte với bản ghi của pipeline (`logs/ksplit/m0_v`).
   * m98 (90 cặp đầu) cho bản ghi trùng gói Zenodo: dừng sau 50 timeout ở cặp thứ 80, 8 kill, 0 crash. Bản ghi của
     pipeline dừng ở cặp thứ 86, vì 4 ô lần đó là crash chứ không phải timeout. Mutant này in gần đúng 16 MB trong 2
     giây, nên ra crash hay timeout tùy tốc độ máy lúc chạy (`logs/ksplit/m98_v90`).
5. **Pipeline tự xong trước:** nó dừng m45 ở cặp 2.034 lúc 23:34, bỏ qua các mutant đã có kết quả, chạy bước faults
   và xong lúc 23:38 (`logs/L3_printtokens_pipeline.log`). Gói tạo lại dùng bản ghi m45 của pipeline.
6. **Lần chạy song song cho m45 kết quả khác** (`results/ksplit_m45.json`): khi 11 nhân cùng bận, m45 dừng ở cặp 80,
   vì 50 trong 80 cặp đầu là timeout, trong khi ở pipeline là crash. Chạy hết 6.384 cặp thì có 2.627 crash và 3.757
   timeout, không cặp nào killed hay survived. Vậy **m45 ra crash hay timeout tùy tải của máy**; nó không bị giết ở lần
   chạy nào. Lần chạy này tốn 6,7 giờ máy.

**Kết quả.** Thư mục của lần chạy chị Trang là nguồn của gói Zenodo, nên so trực tiếp được từng bản ghi
(`results/rawcmp_trang_vs_L3_printtokens.json`):
* `pairs.json`, `gen_stats.json`, `cov_meta.json`, `cov.jsonl`, `clean.json`, `mutants_all.json` và mọi file `fu/`
  trùng từng byte. Vậy cặp test, follow-up, coverage và cặp hợp lệ tái lập được từ source.
* Kill: 135/158 mutant giống hệt. Các mutant lệch chia làm hai nhóm:
  * **Do giới hạn 16 MB**, ở các mutant mà gói Zenodo dừng sau 50 timeout. Một số ô timeout (runner cũ) thành crash
    (code hiện tại), nên mutant chạy tới cặp xa hơn mới đủ 50 timeout: m69 (cặp 984 thay vì 192), m92 (cặp 6.261 thay
    vì 2.289), m98, và m45 (cặp 2.034 thay vì 50). m2 có ô đổi qua lại giữa crash và timeout.
  * **Do kết quả ngẫu nhiên**, ở các mutant không bị dừng: ô killed ↔ survived ở 17 mutant (m6, m18, m31, m32, m35,
    m36, m74, m75, m76, m77, m79, m82, m94, m102, m109, m111, m114), và m89 có 1.215 ô survived → crash cùng 1.212 ô
    crash → survived (cùng số crash, khác chỗ). Chạy lại mỗi ô 5 lần xác nhận 17/18 mutant này có ô không ổn định;
    riêng m82 (1 ô) ra killed ở cả 5 lần, còn gói Zenodo là survived.
* Số mutant bị giết vẫn là 72, như gói Zenodo.
* Bản lỗi SIR (bước faults của pipeline, code hiện tại) trùng byte với gói Zenodo: 3/7 bản bị phát hiện.
* So với gói Zenodo (bảng trên): 6.823/6.851 file trùng byte. Ngoài 23 file `mutants/` và các file suy ra từ chúng,
  `subject_meta.json` chỉ khác ở `ground_truth.crashed_after` (12 thay vì 8) và `kill_stability`.
* Thời gian: kill của 158 mutant tốn 300 phút máy (`results/kill_durations_printtokens.json`), trong đó m45 125 phút,
  m92 40 phút, m69 13 phút; mỗi mutant còn lại tối đa 3,3 phút.

## Đóng gói lại tcas, tot_info, replace bằng `17054f6`

Ba chương trình này đã chạy bằng `9409244`. Dữ liệu pipeline giữ nguyên, chỉ đóng gói lại bằng `17054f6`
(`scripts/pack_sir2.sh L1 <prog>`), rồi so lại với gói Zenodo (`results/cmp_ref_vs_<prog>_17054f6.json`,
`results/meta_diff_ref_vs_<prog>_17054f6.json`):

| | tcas | tot_info | replace |
|---|---|---|---|
| File trùng byte, đóng gói bằng `9409244` (lần trước) | 50 / 141 | 1.494 / 1.720 | 41 / 351 |
| File trùng byte, đóng gói bằng `17054f6` | **138 / 141** | **1.712 / 1.720** | **288 / 351** |
| File còn khác | `subject_meta.json`, `README.md`, `MANIFEST.sha256` | thêm `mutants/m118, m177, m211`, `mutants_all.json`, `expected_metrics.json` | thêm 56 `mutants/*.json`, `faults/v13, v26`, `mutants_all.json`, `expected_metrics.json` |
| Trường khác trong `subject_meta.json` | chỉ `kill_stability` | `kill_stability`; số đếm trong `ground_truth` và một dòng `limitations` (do 3 mutant lệch) | `kill_stability`; số đếm trong `ground_truth` và một dòng `limitations` (do các mutant lệch) |

* Code của bản 1.1.1 nay đã có trong repo (`6c9af72`): `package_version`, `aborted_after_timeouts` của mutant và
  `limitations` được tạo ra đúng như gói Zenodo. Điểm 5 của tcas ("thiếu code bản 1.1.1") nay chỉ còn: **thiếu code
  và dữ liệu của `kill_stability`**. `pack_release.py` đọc mẫu này từ `~/chi/mteval_release/stability_2711/<prog>.json`,
  do `kill_stability.py` / `stab_large.py` tạo ra; cả script lẫn dữ liệu đều không có trong repo.
* Phần còn khác ở tot_info và replace chính là các mutant và bản lỗi đã giải thích trong
  `../2026-11-28_totinfo_replace_repro/` và `../2026-11-28_kill_stability/`, cùng các số đếm suy ra từ chúng.
* Số của dòng "lần trước": `../2026-11-28_tcas_repro/results/cmp_ref_vs_L1.json`,
  `../2026-11-28_totinfo_replace_repro/results/cmp_ref_vs_{totinfo,replace}.json`.

## Hướng dẫn thiếu hoặc sai (tiếp theo 15 điểm của tcas, tot_info, replace)

16. **schedule2: code sinh cặp trong repo không tạo lại được gói Zenodo.** `sir_gen.py` dùng 0,999 cho MR1, MR2 của
    cả schedule2 (dòng 53, 62, 278). Gói Zenodo, `deviations` của gói và README (dòng 81–83) đều là 1,00 cho schedule2.
    Đề xuất: chỉ dùng 0,999 khi chương trình là schedule (sửa 2 dòng); đã kiểm chứng ở `L3b`.
17. **print_tokens: runner tạo ra kill của gói Zenodo không có trong repo.** Đó là `sir_pipeline.py` ngày 24/11 trong
    gói chạy gửi chị Trang (stdout đọc vào bộ nhớ). `runtime.stdout_cap` của print_tokens ghi giới hạn 16 MB cho các
    lần chạy sau 27/11 06:15, nhưng lần chạy 18:18 vẫn không có giới hạn; `deviations` không nhắc. Đề xuất: ghi đúng
    vào `deviations` và `runtime`, hoặc chạy lại print_tokens bằng code hiện tại.
18. **Code và dữ liệu của `kill_stability` không có trong repo.** `pack_release.py` (`6c9af72`) đọc
    `~/chi/mteval_release/stability_2711/<prog>.json`, do `kill_stability.py` / `stab_large.py` tạo ra. Thiếu cả ba thứ
    này thì không gói nào (kể cả tcas) trùng byte với Zenodo. Đề xuất: đẩy script lên repo, hoặc thay mẫu 200 ô bằng
    kết quả chạy lại toàn bộ (đã làm cho 6 chương trình SIR).
19. **`run_faults.sh` mặc định không có print_tokens** (`PROGS` mặc định: tcas totinfo replace schedule schedule2 grep),
    và README không ghi bản lỗi của print_tokens đã được chạy ở đâu, bằng code nào. Chạy lại ở đây (code hiện tại,
    ngay sau bước kill) thì bản lỗi trùng byte với gói Zenodo.
20. **Bước kill không chia được cho nhiều nhân.** Với code hiện tại, m45 của print_tokens một mình chạy 2 giờ 5 phút
    trên một nhân (runner cũ: 3 phút), và thời gian này còn tùy tải của máy. Đề xuất: thêm tuỳ chọn chia mutant theo phần (như `kill_repeat.py`), hoặc dừng một mutant sau
    một số lần crash vì vượt giới hạn stdout, giống `MAX_TO` cho timeout.
21. **schedule: chương trình gốc để sinh cặp được build khác các chương trình khác.** `run_schedule_r0999.sh` dùng
    `gcc -w -O0`, còn `faultmatrix.py` dùng `gcc -std=gnu89 -w -O0`. README bước 2 không ghi lệnh build (bổ sung cho
    điểm 2).

## Chạy lại mỗi ô 5 lần

Cách làm như `../2026-11-28_kill_stability/`:
* Mỗi ô kill (mutant × cặp hợp lệ mà pipeline đã chạy) và mỗi ô bản lỗi (bản lỗi × cặp hợp lệ, cộng chương trình gốc
  `orig` làm đối chứng) được chạy thêm 4 lần bằng `kill_repeat.py`, đúng cách pipeline chạy. Ô nào có từ 2 kết quả khác
  nhau trở lên trong 5 lần là **không ổn định**. Ô timeout không chạy lại.
* Dữ liệu được chạy lại: schedule (`L3`); schedule2 bản tỉ lệ 1,00 (`L3b`), vì đó là bản có follow-up giống gói Zenodo;
  print_tokens (`L3`).
* print_tokens chạy lại trên hai thư mục "view" (`scripts/run_stability3v.sh`, `make_view.py stab`): một view có bản
  ghi của 156 mutant, một view chỉ có `faults/`. **Không chạy lại m45 và m92**: phần lớn ô của chúng crash ở giới hạn
  16 MB sau gần 2 giây, nên mỗi lần chạy lại tốn hàng giờ máy (m45: 1.984 ô crash, m92: 40 phút mỗi lần). Cả hai đều
  có timeout, nên dù sao cũng thuộc nhóm 2 khi lọc ở mức mutant.
* Gộp bằng `scripts/stab_post3.sh`: `stability_merge3.py` (= `stability_merge.py` cộng danh sách mutant cố ý không chạy
  lại), `unflagged_vs_zenodo.py`, `mutant_filter.py`.

Bảng in bằng `python scripts/stability_table3.py results schedule:schedule "schedule2:schedule2 (1,00)"
printtokens:print_tokens`.

| Mục | schedule | schedule2 (1,00) | print_tokens |
|---|---|---|---|
| Mutant đã chạy lại / tổng | 83 / 83 | 124 / 124 | 156 / 158 (không chạy lại m45, m92) |
| Mutant có file thô khớp gói tạo lại (kill, crash, timeout) | 83 / 83 | 124 / 124 | 158 / 158 |
| Ô kill đã chạy lại | 378.677 | 649.962 | 427.443 |
| Ô timeout không chạy lại | 303 | 263 | 1.515 |
| **Ô kill không ổn định** | **0** (0,000%) | **287** (0,044%) | **6.163** (1,442%) |
| Mutant có ô không ổn định | 0 | 2 | 20 |
| Các kết quả gặp trong ô không ổn định | – | KS 287 | CS 4.857, KS 1.185, CT 90, CK 31 |
| Mutant bị giết: theo pipeline / ở mọi lần chạy / ít nhất 1 lần | 49 / 49 / 49 | 42 / 42 / 42 | 72 / 72 / 72 |
| Mutant mà việc bị giết hay không phụ thuộc ô không ổn định | không có | không có | không có |
| Ô lệch với gói Zenodo / trong đó đã bị đánh dấu không ổn định | 0 / 0 (–) | 127 / 62 (48,8%) | 2.988 / 2.431 (81,4%) |
| MS của 30 bộ test gốc, chênh lớn nhất / trung bình (điểm %) | 0,00 / 0,00 | 0,81 / 0,35 | 2,53 / 0,49 |
| Kendall τ_b giữa thứ hạng MS (mọi kill so với kill ổn định) | 1,0000 | 0,9501 | 0,8944 |
| Bản lỗi SIR đã chạy lại | 9 | 10 | 7 |
| Ô bản lỗi: đã chạy lại / không ổn định | 49.959 / 0 | 59.360 / 0 | 44.688 / 0 |
| Bản lỗi có ô không ổn định | không có | không có | không có |
| Bản lỗi mà việc bị phát hiện hay không phụ thuộc ô không ổn định | không có | không có | không có |
| Chương trình gốc (đối chứng): ô chạy lại / không ổn định / kill | 5.551 / 0 / 0 | 5.936 / 0 / 0 | 6.384 / 0 / 0 |

| Mục | schedule | schedule2 (1,00) | print_tokens |
|---|---|---|---|
| Mutant / trùng Zenodo (kill, crash, timeout, cờ dừng) | 83 / 83 | 124 / 122 | 158 / 135 |
| 1. Có ô không ổn định: số mutant / trùng Zenodo | 0 / 0 | 2 / 0 | 20 / 0 |
| 2. Không có ô không ổn định nhưng có timeout (ở gói tạo lại hoặc gói Zenodo) | 7 / 7 | 7 / 7 | 32 / 30 |
| **3. Còn lại: số mutant / trùng Zenodo** | 76 / 76 | 115 / 115 | 106 / 105 |
| Nhóm 3, mutant bị giết: gói tạo lại / gói Zenodo | 48 / 48 | 40 / 40 | 45 / 45 |
| Nhóm 1, mutant bị giết: gói tạo lại / gói Zenodo | 0 / 0 | 2 / 2 | 18 / 18 |

* **schedule:** không ô nào đổi kết quả qua 5 lần chạy; bỏ 7 mutant có timeout thì 76/76 mutant còn lại trùng Zenodo.
* **schedule2 (tỉ lệ 1,00):** 287 ô không ổn định, đều là killed ↔ survived, và chỉ ở m120, m123: đúng 2 mutant lệch
  Zenodo. 62/127 ô lệch đã bị đánh dấu; 65 ô còn lại cũng nằm trong 2 mutant đó. Phần lõi 115/115 trùng Zenodo.
* **print_tokens:**
  * 6.163 ô không ổn định ở 20 mutant. Nhiều nhất là m89 (4.856 ô, crash ↔ survived): mutant `cxx_remove_void_call`
    ở dòng 42 làm chương trình crash lúc có lúc không. 1.185 ô đổi giữa killed và survived.
  * 2.431/2.988 ô lệch Zenodo (81,4%) đã bị đánh dấu. 556 trong 557 ô chưa đánh dấu nằm trong các mutant đã có ô
    không ổn định.
  * Ô còn lại là 1 ô của m82: survived ở gói Zenodo, killed ở cả 5 lần chạy ở đây. Vì vậy phần lõi chỉ trùng 105/106.
    Ô này phụ thuộc máy, hoặc đổi kết quả rất hiếm.
  * Nhóm 2 có 2 mutant lệch, m45 và m92: lệch do giới hạn 16 MB, và đây cũng là 2 mutant không chạy lại.
* **Đối chứng:** chương trình gốc không có ô nào đổi kết quả ở cả 3 chương trình; mọi ô bản lỗi đều ổn định.
* **MS của 30 bộ test gốc** khi chỉ tính kill ổn định: schedule không đổi; schedule2 lệch tối đa 0,81 điểm %
  (τ_b 0,9501); print_tokens lệch tối đa 2,53 điểm % (τ_b 0,8944), tức thứ tự các bộ test có đổi.

## Đề xuất

1. **schedule2:** sửa `sir_gen.py` để chỉ schedule dùng 0,999 (2 dòng, như `L3b`). Gói schedule2 trên Zenodo giữ
   nguyên được: sinh lại với 1,00 thì trùng byte, trừ 2 mutant có ô ngẫu nhiên.
2. **print_tokens:** ghi đúng `runtime.stdout_cap` và thêm vào `deviations` rằng kill được chạy bằng runner cũ. Đưa
   runner đó vào repo dưới tên riêng, hoặc phát hành lại print_tokens bằng code hiện tại (gói ở
   `~/IT5440/mteval_repro/pkg/L3_17054f6/printtokens`).
3. **Code chạy:** coi lần chạy chạm giới hạn 16 MB như timeout, vì cả hai đều nghĩa là chương trình chạy mãi không dừng;
   hoặc đặt giới hạn lớn hơn lượng output có thể in ra trong `T_SIDE`. Khi đó kết quả không còn tùy tải của máy (m45,
   m98), và các mutant như m45 lại bị dừng sau 50 timeout như ở runner cũ (dự đoán từ `diag_outcap`, chưa chạy thử).
4. **`kill_stability`:** đưa script và dữ liệu lên repo, hoặc thay mẫu 200 ô bằng kết quả chạy lại toàn bộ (các file
   `stability_<prog>.json` ở đây và ở `../2026-11-28_kill_stability/`).
5. **Ô không ổn định:** như `../2026-11-28_kill_stability/`: phát hành kèm danh sách ô không ổn định và ghi vào
   `limitations`; Nhóm 2 chấm độ đo trên cả gói đầy đủ lẫn phần lõi (`rest.ids` trong `mutant_filter_<prog>.json`).
6. **Bước kill:** thêm tuỳ chọn chia mutant cho nhiều nhân (như `pt_kill_part.sh` + `make_view.py`) trước khi tạo lại
   grep (79 mutant dừng sau 50 timeout).
7. **README của `factory/release_v1`:** ghi lệnh build chương trình gốc của từng chương trình (điểm 2, 21), thêm
   print_tokens vào `run_faults.sh` (điểm 19).

## Lệnh đã chạy

Trên intekcom, trong `~/IT5440/mteval_repro` (`R`). Code ở `src_17054f6` (git worktree của `17054f6`), script của
`factory/release_v1/sir` chép vào `L3/sir_build/scripts` và `L3b/sir_build/scripts`; các script của thư mục này nằm
ở `notes/`.

```bash
# 1. tạo lại từ đầu (sinh cặp, build, list, cov, clean, kill, faults), mỗi chương trình 1 nhân
bash notes/run_sir_level3.sh schedule dc_sqlite:latest 13
bash notes/run_sir_level3.sh schedule2 dc_sqlite:latest 14
bash notes/run_sir_level3.sh printtokens dc_sqlite:latest 15
LV=L3b MIRROR=$R/L3/sir_mirror/x NOTE="sir_gen.py schedule ratio patched back to 1.00" \
  bash notes/run_sir_level3.sh schedule2 dc_sqlite:latest 12          # L3b: sir_gen.py sửa dòng 53, 62
# print_tokens: các mutant sau m45 chia 5 phần, m45 chia 11 phần
bash notes/pt_kill_part.sh <phần> <nhân> 5                            # phần 0..4
bash notes/kill_split.sh 45 full 11 "<shard>:<nhân> ..."; bash notes/kill_split_merge.sh 45 full <nhân>
# 2. đóng gói, kiểm tra, so với gói Zenodo
bash notes/post_sir3.sh L3 schedule; bash notes/post_sir3.sh L3 schedule2
bash notes/post_sir3.sh L3b schedule2 _r100; bash notes/post_sir3.sh L3 printtokens
bash notes/pack_sir2.sh L1 tcas; bash notes/pack_sir2.sh L1 totinfo; bash notes/pack_sir2.sh L1 replace   # đóng gói lại bằng 17054f6
# 3. chạy lại mỗi ô thêm 4 lần
bash notes/run_stability3.sh 4 schedule 8 4                                                   # nhân 4-11
LV=L3b MIRROR=$R/L3/sir_mirror/x CPUS="4 6 7 8 9 10 11 12 13" bash notes/run_stability3.sh 4 schedule2 9 0
SKIP=45,92 CPUS="4 5 6 7 8 9 10 11 12" bash notes/run_stability3v.sh 4 printtokens 9 0 m   # 156 mutant
CPUS="13 14" bash notes/run_stability3v.sh 4 printtokens 2 0 f                             # bản lỗi và orig
bash notes/stab_post3.sh L3 schedule; bash notes/stab_post3.sh L3b schedule2; SKIP_MUTANTS=45,92 bash notes/stab_post3.sh L3 printtokens
# 4. chẩn đoán print_tokens
python3 notes/raw_compare.py ~/goi_chay_sir_2prog_27-11/work/sir_build/pairs/printtokens_xie L3/sir_build/pairs/printtokens_xie logs/rawcmp_trang_vs_L3_printtokens.json
# diag_outcap.py: trong dc_sqlite, nhân 13 (xem đầu file)
```

## Các file

| File | Nội dung |
|---|---|
| `results/summary_<prog><tag>.json` | Số liệu tổng hợp đọc từ file kết quả của pipeline (`summarize_sir3.py`); `<tag>` = `_r100` cho schedule2 bản tỉ lệ 1,00 |
| `results/cmp_ref_vs_<prog><tag>.json` | So từng file với gói Zenodo (`compare_packages.py`) |
| `results/kill_diff_<prog><tag>.json`, `results/cell_agreement_<prog><tag>.json` | So kill từng mutant và từng ô |
| `results/meta_diff_ref_vs_<prog><tag>.json` | So `subject_meta.json` từng trường |
| `results/mteval_audit_<prog>_ref.json`, `results/mteval_audit_<prog><tag>_new.json` | `mteval dataset audit` của gói Zenodo và gói tạo lại |
| `results/checkA_<prog><tag>_new.txt` | `check_package.py` (mức A) của gói tạo lại |
| `results/cmp_ref_vs_<prog>_17054f6.json`, `results/meta_diff_ref_vs_<prog>_17054f6.json` | tcas, tot_info, replace đóng gói lại bằng `17054f6`, so với Zenodo |
| `results/cmp_9409244_vs_17054f6_<prog>.json` | Gói đóng gói bằng `9409244` so với gói đóng gói bằng `17054f6` |
| `results/rawcmp_levelB_vs_L3_<prog>.json` | Thư mục level B của Chi so với lần chạy ở đây (schedule, schedule2) |
| `results/rawcmp_trang_vs_L3_printtokens.json` | Thư mục lần chạy của chị Trang so với lần chạy ở đây (print_tokens) |
| `results/diag_outcap_printtokens.json` | m45 và 13 mutant khác chạy theo runner cũ và code hiện tại |
| `results/kill_durations_printtokens.json` | Thời gian kill từng mutant print_tokens (`scripts/kill_durations.py`, từ thời điểm ghi bản ghi) |
| `results/ksplit_m45.json`, `results/raw/ksplit_m45/`, `logs/ksplit/` | Lần chạy m45 chia 11 nhân (`kill_split.py`, `ksplit_summary.py`) và hai lần kiểm chứng (m0, m98) |
| `results/stability_<prog>.json`, `results/mutant_filter_<prog>.json`, `results/unflagged_vs_zenodo_<prog>.json` | Chạy lại mỗi ô 5 lần |
| `results/raw/<prog>/*.jsonl` | Dữ liệu thô của lần chạy lại (mã cặp của pipeline) |
| `results/reference_zenodo_checksums.txt` | md5, sha256 của 3 gói Zenodo |
| `logs/` | log pipeline, đóng gói, các phần kill của print_tokens, chạy lại (`logs/stability/`) |
| `scripts/` | các script kể trên |
| `SHA256SUMS` | `sha256sum -c SHA256SUMS` (mọi file trong thư mục này, trừ README) |
