# Tái lập dataset tcas từ đầu và so với gói trên Zenodo (28/11/2026)

Người chạy: Việt (nhóm 1). Việc được giao: lấy source code nhánh `fix/audit-22-11` (commit `9409244`), làm theo
`factory/release_v1` để tạo lại gói tcas từ đầu, rồi so với `mteval_tcas_v1.tar.gz` trên Zenodo (bản nháp 24424157).
Máy: `intekcom@222.252.10.175`, thư mục `~/IT5440/mteval_repro`. Mức 1 chạy trên nhân 14 với image `dc_sqlite:latest`
(image của bản phát hành). Mức 2 chạy trên nhân 15 với `dc_sqlite:old_mcvalidity` (build độc lập trên máy này ngày 18/11).

## Kết luận

* **Dữ liệu tái lập được hoàn toàn.** 50/141 file trùng từng byte với gói Zenodo, gồm `pairs.json`, `clean.json`,
  `elements.npz`, `elements_meta.json`, 42 file `faults/`, `expected_metrics.json`, `mr_spec.json`, `population.json`.
  Kết quả kill của 87 mutant (`kills`, `crashes`, `timedout`, `reached`, kể cả `id`) cũng trùng khớp.
* **91 file còn khác chỉ do metadata của bản 1.1.1 trên Zenodo, chưa có code trong repo** (mục "So với gói Zenodo").
  Nếu thêm trường `"aborted_after_timeouts": false` vào mỗi mutant, thì cả 87 file `mutants/m*.json` và
  `mutants_all.json` trùng từng byte.
* **Không phụ thuộc image:** Mức 1 và Mức 2 cho 141/141 file trùng từng byte. Coverage của cả 4.089 cặp khớp với mã
  băm level B của Chi (`~/chi_levelB_sir/partial/hash_tcas_xie.tsv`).
* **Thời gian:** 34 phút trên 1 nhân, gồm sinh cặp, build, list, cov, clean, kill và faults. Đóng gói khoảng 1 phút.
* Có **10 chỗ hướng dẫn thiếu hoặc sai**, và **1 vấn đề chất lượng dữ liệu** (test đọc ngoài mảng). Xem hai mục cuối.

## Kết quả từng bước

| Bước | Script | Kết quả | So với gói Zenodo |
|---|---|---|---|
| 1. Tải SIR tcas | `curl` + `sir/SIR_MIRROR_SHA256SUMS` | `tcas_2.0.tar.gz: OK`. Universe 1.608 test (1.578 test đủ 12 tham số), 41 bản lỗi | — |
| 2. Sinh cặp | `gen_tcas_xie.py` seed mặc định; chương trình gốc build bằng `gcc -std=gnu89 -w -O0` | 4.089 cặp: MR1 1.559, MR2 1.474, MR3 1.056 | `pairs.json` trùng byte |
| 3. build, list | `run_tcas.sh` | 87 mutant (`cxx_all`) | trùng (cả `id`) |
| 4. cov | `run_tcas.sh` | 4.089 cặp; 65 dòng, 66 nhánh, 9 hàm; 12 phút | `elements.npz` trùng byte |
| 5. clean | `run_tcas.sh` | 4.082 `pass`, 7 `fail` | `clean.json` trùng byte |
| 6. kill | `run_tcas.sh` | 49/87 mutant bị giết, 80 được chạy tới, 5.234 ô kill, 1 mutant crash, 0 timeout; 12 phút | trùng |
| 7. faults | lệnh tcas của `run_faults.sh` | 41 bản lỗi build được, 38 bị phát hiện (không phát hiện: v14, v36, v40); bản `orig` không có kill | `faults/` trùng byte |
| 8. Đóng gói | `sir_pack.py` → `pack_release.py` → `to_schema_v1.py` | `--check`: 4.089 cặp, 4.082 hợp lệ, 87 mutant, 30 dòng `expected_metrics` | xem mục dưới |
| 9. Kiểm tra | `check_package.py` (A và B), `audit_bench.py`, `mteval dataset audit` | Manifest 140 file OK, schema OK, `expected_metrics` lệch 0; audit 0 lỗi, 3 cảnh báo | audit của hai gói giống hệt |

Ba cảnh báo của `mteval dataset audit` có ở cả hai gói:
* G7: 1 mutant crash trên ≥ 90% số cặp.
* C1: chỉ có 65 dòng.
* C5: 91% cặp có coverage hai phía giống nhau, khớp với cột Audit trong README của repo.

## So với gói Zenodo

Gói tải về: 594.598 byte, md5 `1ecabf33aafea416412e30fda334363e` (khớp checksum của Zenodo, `download_draft.py` báo
`md5 OK`). Gói này **không phải** bản preview ghi trong `mteval/data/catalog.json` (577.617 byte).

| Nhóm file | Kết quả | Nguyên nhân |
|---|---|---|
| `pairs.json`, `clean.json`, `elements.npz`, `elements_meta.json`, `faults/*` (42), `expected_metrics.json`, `mr_spec.json`, `population.json`, `fetch_inputs.sh` | trùng từng byte | — |
| `mutants/m*.json` (87), `mutants_all.json` | nội dung kill trùng; thiếu 2 trường | `cxx_default`: phải truyền danh sách mutant cxx_default làm tham số thứ 4 của `sir_pack.py`, mà hướng dẫn không ghi. Dựng lại được (mục 4 bên dưới), sau đó trường này khớp: 29/87 `true`. `aborted_after_timeouts` (toàn `false`): không có code nào trong repo thêm trường này vào mutant |
| `subject_meta.json` | thiếu 3 mục | `package_version` là `1.1.1` trên Zenodo, còn code cho `1.1.0`; `ground_truth.aborted_after_timeouts`; `kill_stability` (chạy lại 200 ô kill, 200/200 khớp). Không có code trong repo |
| `README.md` | khác 3 dòng | số phiên bản, mô tả trường mutant, dòng "Kill stability" |
| `MANIFEST.sha256` | khác | hệ quả của các dòng trên |

Chi tiết từng trường: `results/cmp_ref_vs_L1.json` (đóng gói đúng như README) và `results/cmp_ref_vs_L1b.json` (có
thêm danh sách cxx_default).

## Hướng dẫn thiếu hoặc sai (đề xuất sửa)

1. **Seed sinh cặp ghi sai.** `subject_meta.json` (`runtime.pair_generation_seed`, kể cả trong gói Zenodo) và
   `docs/release_v1/DATASHEET.md` ghi `20261124`. Nhưng cặp của tcas chỉ trùng khi dùng seed mặc định của
   `gen_tcas_xie.py` là `20261123`. Với `20261124`, có 1.429 cặp MR2 khác. Seed `20261124` là của `sir_gen.py` (các
   chương trình SIR khác).
2. **Không ghi chương trình gốc dùng để sinh cặp được build thế nào.** Build bằng `gcc -std=gnu89 -w -O0` (gcc 11.4
   trong image) thì trùng. Build bằng `clang-15 -O0` thì 207 cặp khác, vì có test đọc ngoài mảng (mục cuối).
3. **Thiếu lệnh `docker run` cho tcas.** README bước 2 ghi `docker run ... dc_sqlite python3 sir_gen.py ...` (lược
   tham số). `run_tcas.sh` chỉ là phần chạy bên trong container. Mình dựng lại lệnh theo lệnh tcas trong
   `run_faults.sh`: `-v $HOME/sir_build:/w -v .../source.orig:/src:ro`. Bước `faults` không nằm trong `run_tcas.sh`.
4. **Thiếu bước tạo danh sách mutant cxx_default.** Cách dựng lại: build tcas với `MULL_CFG=/app/mull.yml` (cấu
   hình mặc định của image) **ở cùng đường dẫn** `/w/out/tcas_xie` (vì `id` của mutant chứa đường dẫn), chạy phase
   `list`, được 29 mutant. Truyền file đó làm tham số thứ 4 của `sir_pack.py`.
5. **Thiếu code của bản 1.1.1** (`aborted_after_timeouts` trong mutant, `kill_stability`, `package_version` 1.1.1).
   Commit `9409244` cho ra bản 1.1.0.
6. **README bước 4 thiếu `to_schema_v1.py`**, trong khi gói trên Zenodo là schema v1. Đường dẫn cũng không khớp:
   README gọi `sir_pack.py ~/sir_build/pairs/<prog>_xie`, nhưng tcas ghi ra `~/sir_build/out/tcas_xie`, và
   `pack_release.py` đọc `~/sir_build/release/tcas` cùng `~/sir_build/out/tcas_xie/faults`.
7. **Cần 2 image chỉ build được từ repo private `mc-validity`.** Đó là `dc_sqlite` (cho mọi bước chạy) và `evalpy`
   (`sir_pack.py` ghi "runs in the evalpy image"). Người ngoài nhóm chưa tái lập được "chỉ với source code" của mteval.
8. **Đường dẫn và tên cố định:** `$HOME/sir_build`, `$HOME/sir_mirror`, container `chi-sir-*`, tag `dc_sqlite`
   (`build_images.sh`). Trên máy dùng chung, mình phải chạy với `HOME` riêng (như `run_all_teammate.sh`).
9. **Docker 29 (containerd)** báo ID image là digest của manifest (`04d2d345…`), không phải `113fd8dd…` ghi trong
   `subject_meta.json` và `run_all_teammate.sh`. Trang đã gặp lỗi này.
10. **`download_draft.py` treo trên máy có IPv6 hỏng** (intekcom): `urllib` chờ hết timeout ở địa chỉ IPv6, với file
    là 3.600 s. Mình chạy đúng script đó, chỉ bọc thêm `socket.getaddrinfo` ép IPv4 (lệnh ở dưới).

## Chất lượng dữ liệu: test đọc ngoài mảng

`tcas.c` đọc `Positive_RA_Alt_Thresh[Alt_Layer_Value]` (mảng 4 phần tử). 33/1.578 test của universe có
`Alt_Layer_Value` ngoài 0..3 (giá trị -1, 4, 5, 9), nên chương trình đọc ra ngoài mảng (hành vi không xác định). Kết
quả của các test này tuỳ compiler:

* 60 cặp có ít nhất một phía đọc ngoài mảng; 54 cặp vẫn hợp lệ (MR1 29, MR2 25), 41 cặp nằm trong 10 bộ test gốc.
* **6/7 cặp `fail` của `clean.json` là do lỗi này, không phải vi phạm MR.** Sinh cặp bằng bản gcc thì quan hệ giữ
  (ví dụ `xie_mr1_t1460`: 0/0), nhưng phase `clean` chạy bản clang + Mull thì ra 2/0. Chỉ `xie_mr2_t982` vi phạm thật.
* Ảnh hưởng tới kill: 51/5.234 ô kill nằm trên các cặp này (14 mutant, 12 bản lỗi). Không mutant hay bản lỗi nào
  **chỉ** bị phát hiện nhờ các cặp này, nên số 49 mutant bị giết không đổi. Số liệu: `results/oob_impact.json`.
* Đề xuất: đánh dấu 60 cặp này không hợp lệ (hoặc bỏ 33 test nguồn khỏi universe), và ghi vào `deviations`.

## Lệnh đã chạy

```bash
# Mức 1 (Mức 2: L2, dc_sqlite:old_mcvalidity, nhân 15). Script đầy đủ: scripts/run_level.sh
H=~/IT5440/mteval_repro/L1; X=$H/sir_mirror/x; U="$(id -u):$(id -g)"   # HOME của các script = $H
cp src/factory/release_v1/sir/* $H/sir_build/scripts/
curl -fsSL -o tcas_2.0.tar.gz https://github.com/xuexuehan/Siemens-suite/raw/4c5c26a/tcas_2.0.tar.gz   # + sha256sum -c
docker run --rm --cpuset-cpus 14 --memory 2g -u "$U" -v $H/sir_build:/w -v $X/tcas:/sir:ro --entrypoint bash dc_sqlite:latest -c \
  "set -e; mkdir -p /w/gen/orig && cd /w/gen/orig && cp /sir/source.alt/source.orig/tcas.c . && gcc -std=gnu89 -w -O0 tcas.c -o orig.exe && \
   python3 /w/scripts/gen_tcas_xie.py /sir/testplans.alt/universe /w/gen/orig/orig.exe /w/out/tcas_xie"     # seed mặc định 20261123
docker run --rm --cpuset-cpus 14 --memory 2g -u "$U" -v $H/sir_build:/w -v $X/tcas/source.alt/source.orig:/src:ro \
  --entrypoint bash dc_sqlite:latest /w/scripts/run_tcas.sh                                  # build list cov clean kill
docker run --rm --cpuset-cpus 14 --memory 2g -u "$U" -v $H/sir_build:/w -v $X/tcas/source.alt/source.orig:/src:ro \
  -v $X/tcas/versions.alt/versions.orig:/vers:ro --entrypoint python3 dc_sqlite:latest /w/scripts/sir_tcas_pipeline.py faults /src /w/out/tcas_xie
# danh sách cxx_default (mục 4): cùng đường dẫn /w/out/tcas_xie, cấu hình Mull mặc định
docker run --rm --cpuset-cpus 14 --memory 2g -u "$U" -v $H/sir_build:/w -v $H/sir_build/out_cxxdefault/tcas_xie:/w/out/tcas_xie \
  -v $X/tcas/source.alt/source.orig:/src:ro -e MULL_CFG=/app/mull.yml --entrypoint bash dc_sqlite:latest -c "cd /w && python3 scripts/sir_tcas_pipeline.py build /src out/tcas_xie && python3 scripts/sir_tcas_pipeline.py list /src out/tcas_xie"
# đóng gói trong image evalpy (scripts/pack_level.sh), thêm tham số thứ 4 cho sir_pack.py
sir_pack.py $H/sir_build/out/tcas_xie $H/sir_build/release/tcas tcas $H/sir_build/out/tcas_xie/mutants_cxx_default.json
pack_release.py tcas OUT/preview && to_schema_v1.py OUT/preview/mteval_tcas_v1 OUT/final/mteval_tcas_v1
# gói mẫu: token qua stdin; ép IPv4 vì IPv6 của máy hỏng
python3 -I -c "import runpy, socket, sys; g = socket.getaddrinfo; socket.getaddrinfo = lambda h, p, f=0, *a, **k: g(h, p, socket.AF_INET, *a, **k); \
  sys.argv = ['download_draft.py'] + sys.argv[1:]; runpy.run_path('download_draft.py', run_name='__main__')" 24424157 ref mteval_tcas_v1.tar.gz
```

Giờ trong `logs/`: dòng có ngày là giờ máy (UTC+7), dòng chỉ có giờ là giờ trong container (UTC).

## Các file

| File | Nội dung |
|---|---|
| gói tạo lại (không có trong git vì `.gitignore` chặn `*.tar.gz`) | intekcom: `~/IT5440/mteval_repro/export/rebuilt_mteval_tcas_v1.tar.gz` (bản 1.1.0 + `cxx_default`), sha256 `63e558dbac8dc97af8608413b24a52d3ea09c5102cfbb6c0cce7241059055b3b` |
| `results/summary.json` | số liệu tổng hợp của lần chạy (đọc từ các file kết quả) |
| `results/cmp_ref_vs_L1.json`, `cmp_ref_vs_L1b.json`, `cmp_L1_vs_L2.json` | so sánh từng file (`scripts/compare_packages.py`) |
| `results/oob_impact.json` | ảnh hưởng của các cặp đọc ngoài mảng (tính trên gói Zenodo) |
| `results/mteval_audit_ref.json`, `mteval_audit_pkg.json`, `L1_audit_bench.json` | audit của gói Zenodo và gói tạo lại |
| `results/mutants_cxx_default.json`, `gen_stats.json`, `reference_zenodo_checksums.txt` | danh sách cxx_default dựng lại, thống kê sinh cặp, checksum gói Zenodo |
| `scripts/` | `run_level.sh` (tạo lại), `pack_level.sh` (đóng gói), `compare_packages.py`, `cmp_pairs.py`, `summarize.py`, `oob_impact.py` |
| `logs/` | log pipeline Mức 1 và 2, sinh cặp, đóng gói, audit |
| `SHA256SUMS` | `sha256sum -c SHA256SUMS` (các file trong thư mục này, trừ README) |

## Câu hỏi cho Chi

1. Sửa seed của tcas thành `20261123` trong `subject_meta.json` và DATASHEET?
2. Code tạo bản 1.1.1 (`aborted_after_timeouts`, `kill_stability`) nằm ở đâu? Có thể đẩy lên nhánh không?
3. Danh sách cxx_default của tcas có được tạo như mục 4 không?
4. 60 cặp đọc ngoài mảng: đánh dấu không hợp lệ, bỏ test nguồn, hay giữ và ghi vào `deviations`?
5. Có cần thêm bước build lại `dc_sqlite`, `evalpy` từ đầu (Mức 3) không? `/home` trên intekcom còn khoảng 32 GB.
