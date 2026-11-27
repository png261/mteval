# Kết quả chạy SIR: print_tokens, print_tokens2 (27/11/2026)

Người chạy: Trang (nhóm 1). Gói chạy: `goi_chay_sir_2prog_27-11` của Chi (MR của Xie et al. 2013).
Server: `intekcom@222.252.10.175`, thư mục `~/goi_chay_sir_2prog_27-11`, nhân 9 (print_tokens) và 12 (print_tokens2).

## Kết quả

| Chương trình | Coverage | Clean | Kill mutant | Trạng thái |
|---|---|---|---|---|
| print_tokens | 6.673 / 6.673 cặp | 6.384 pass, 289 fail | 158 / 158 | `complete=yes` |
| print_tokens2 | 5.295 / 6.651 cặp | chưa chạy | 0 / 157 | `complete=no`, lỗi ở cặp `xie_mr3_t2275` (xem bên dưới) |

## Các file

| File | Nội dung |
|---|---|
| `printtokens_done.tgz` | `sir_build/pairs/printtokens_xie/` (pairs, cov.jsonl, clean.json, mutants/*.json) và log |
| `printtokens2_done.tgz` | phần coverage đã chạy được, kèm log có lỗi |
| `SUMMARY.txt`, `SHA256SUMS` | do `run_all.sh` sinh ra |
| `run_all.log` | log tổng, có ghi chú các lần dừng và chạy lại |

Giải nén và kiểm tra:

```bash
sha256sum -c SHA256SUMS
tar -xzf printtokens_done.tgz
```

## Kiểm tra nhanh chất lượng (print_tokens)

- Coverage hai bên A (nguồn) và B (follow-up) khác nhau ở 76% số cặp (5.056 / 6.673), tính theo tập dòng được chạy.
  Số lần chạy khác nhau ở 91% số cặp.
- Có 2.933 hồ sơ coverage khác nhau trên 6.673 cặp.
- 289 / 6.673 cặp vi phạm MR ngay trên chương trình gốc (status `fail` trong `clean.json`). Các cặp này bị loại khỏi bước kill.
- Mutant:
  - 72 / 158 bị ít nhất một cặp giết. Trong số đó, số cặp giết mỗi mutant có trung vị 328, nhỏ nhất 1, lớn nhất 5.075.
  - **77 / 158 có cặp chạy tới nhưng không cặp nào giết.** Có thể là mutant tương đương, hoặc MR không nhạy với lỗi này. Cần xem lại.
  - 9 / 158 không cặp nào chạy tới.

## Sự cố trong lúc chạy

1. **Docker 29 báo sai ID image.** Server dùng Docker 29.6.2 với containerd image store. Ở cấu hình này, `docker image inspect -f '{{.Id}}'`
   trả về digest của manifest (`sha256:04d2d345…`) chứ không phải digest của config (`sha256:113fd8dd…`) như `run_all.sh` kiểm tra.
   Hai digest là cùng một image: manifest `04d2d345…` trong `dc_sqlite.tar.zst` trỏ tới config `113fd8dd…`.
   Đã chạy `run_all_docker29.sh`. File này giống hệt `run_all.sh`, chỉ khác dòng 33:
   ```diff
   - [ "$id" = "$IMG_ID" ] || die ...
   + [ "$id" = "$IMG_ID" ] || [ "$id" = sha256:04d2d345775130595ffebbac654bc9c893eca1fc94770817d29a53b45ca54ec3 ] || die ...
   ```
   Cặp test, danh sách mutant và các script trong `work/sir_build/scripts/` không bị sửa.
   Image `dc_sqlite` cũ trên server, đang được mc-validity RQ1 dùng, được giữ lại với tên `dc_sqlite:old_mcvalidity`.
2. **Bị ngắt lúc 06:51 do Ctrl+C**, khi đã chạy khoảng 50% coverage. Đã chạy tiếp từ chỗ dừng lúc 18:18, phần đã xong được giữ lại.
3. **Chuyển nhân.** Nhân 11 trùng với container `chi-levelB-cvc4-*` (cpuset 10,11), nên print_tokens2 chuyển sang nhân 12.

## Lỗi print_tokens2 (cần Chi quyết định)

Bước `cov` dừng ở cặp `xie_mr3_t2275` (MR3, `pt_subset`; input nguồn `inputs:uslin.1486`, follow-up `fu:xie_mr3_t2275`). Lỗi:

```
gcovr.gcov_parser.NegativeHits: Got negative hit value in gcov line 'branch  1 taken -4124118414583848713'
caused by a bug in gcov tool, see https://gcc.gnu.org/bugzilla/show_bug.cgi?id=68080
```

Chạy lại `gcovr` trên một bản sao của `build/cov` cho đúng lỗi này, nên chạy lại script cũng sẽ dừng đúng ở cặp đó.
Có thể chương trình chạy quá `T_SIDE=2` giây và file `.gcda` bị ghi dở; điều này chưa được kiểm chứng.

Có hai hướng sửa, cả hai đều phải sửa `sir_pipeline.py` nên chưa làm:
- loại cặp này ra (và ghi lại lý do);
- hoặc gọi `gcovr` với `--gcov-ignore-parse-errors=negative_hits.warn`.

Phần coverage đã chạy được giữ ở `work/` trên server, chạy tiếp được sau khi sửa:

```bash
cd ~/goi_chay_sir_2prog_27-11 && CORES="9 12" bash run_all_docker29.sh
```
