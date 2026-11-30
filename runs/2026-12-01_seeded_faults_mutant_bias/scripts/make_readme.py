#!/usr/bin/env python3
"""Write README.md (Vietnamese) of runs/2026-12-01_seeded_faults_mutant_bias from results/summary.json and the other
result files, so that the tables carry no retyped number. Usage: make_readme.py RUN_DIR"""
import json
import os
import sys

RUN = sys.argv[1]
R = os.path.join(RUN, "results")
S = json.load(open(os.path.join(R, "summary.json"), encoding="utf-8"))
XC = json.load(open(os.path.join(R, "crosscheck_nhom2.json"), encoding="utf-8"))
FETCH = open(os.path.join(R, "sqlancer_bugs_fetch.txt"), encoding="utf-8").read().strip()
SUBJ = ["tcas", "totinfo", "replace", "schedule", "schedule2", "printtokens", "sqlite", "duckdb"]
SIR = SUBJ[:6]
NAME = {"tcas": "tcas", "totinfo": "tot_info", "replace": "replace", "schedule": "schedule", "schedule2": "schedule2",
        "printtokens": "print_tokens", "sqlite": "SQLite", "duckdb": "DuckDB"}
GT = {"G1_MS_mt": "G1 MS_mt (mọi mutant)", "G2_MS_min": "G2 mutant tối thiểu", "G3_MS_dedup": "G3 bỏ mutant trùng",
      "G4_MS_core": "G4 phần lõi (ổn định, không timeout)", "G5_MS_default": "G5 chỉ cxx_default",
      "G6_MS_opbal": "G6 cân bằng toán tử", "G7_MS_strict": "G7 kill chặt (bỏ ô crash)", "G8_FD_seeded": "G8 lỗi cài tay"}
P, SD = S["profile"], S["seeded"]


def f(x, nd=2):
    return "—" if x is None else f"{x:.{nd}f}".replace(".", ",")


def pc(x):
    return "—" if x is None else f"{100 * x:.0f}%"


def tally(t):
    s = f"{t.get('holds', 0)} giữ · {t.get('fails', 0)} ngược · {t.get('unclear', 0)} chưa rõ"
    return s + (f" · {t['undefined']} không tính được" if t.get("undefined") else "")


L = []
w = L.append
w("# 2026-12-01: lỗi cài tay, lỗi thật và bias của mutant (Việt, Nhóm 1)\n")
w("Việc tuần 30/11–06/12 trong `việc tuần này.txt`: (1) làm rõ lỗi cài tay, tìm thêm lỗi thật cho các bộ chưa có;"
  " (2) làm rõ cách cài mutant và xem nó có gây bias làm sai bước đánh giá không. Chạy trên intekcom ngày 01/12/2026,"
  " thư mục `~/IT5440/mteval_bias_2026-12-01`, image `python:3.12-slim` với venv có sẵn, không mạng, 4 nhân."
  " Dữ liệu chỉ đọc: 6 gói SIR bản 1.1.1 tải từ Zenodo ngày 28/11 (`~/IT5440/mteval_repro/ref`), gói SQLite và DuckDB"
  " bản 1.0.2 trong `~/.cache/mteval/subjects` (thành viên khác tải). Thư viện `mteval` lấy từ nhánh main @4dc2086.\n")
w("Báo cáo đầy đủ bằng tiếng Việt: `C:\\IT5440\\NewProject\\Bao_cao_tuan_loi_cai_tay_mutant_01-12-2026.docx`.\n")

w("## 1. Lỗi cài tay (6 gói SIR)\n")
w("| Chương trình | Bản lỗi cài tay | MR phát hiện | Mutant | Mutant bị giết |")
w("|---|---:|---:|---:|---:|")
for s in SIR:
    p = P[s]
    w(f"| {NAME[s]} | {p['seeded']['versions']} | {p['seeded']['detected']} | {p['mutants']} | {p['killed']} |")
det = sum(v["detected"] for v in SD["by_program"].values())
w(f"| **Tổng** | **{SD['n']}** | **{det}** | **{sum(P[s]['mutants'] for s in SIR)}** | **{sum(P[s]['killed'] for s in SIR)}** |\n")
w("Mull (`cxx_all`, mutant bậc 1) có tạo được thay đổi của bản lỗi không (đọc từng diff, `results/seeded/seeded_labels.csv`):\n")
w("| Mức | Số bản | MR phát hiện |")
w("|---|---:|---:|")
for k, lab in (("exact", "trùng khớp"), ("combo", "tổ hợp nhiều mutant"), ("effect", "cùng hiệu ứng"),
               ("family", "cùng loại, khác giá trị"), ("none", "Mull không có loại này")):
    if SD["mull"].get(k, {}).get("n"):
        w(f"| {lab} | {SD['mull'][k]['n']} | {SD['mull'][k]['detected']} |")
w("")

w("## 2. Lỗi thật\n")
rb = S["sqlite_realbugs"]
w(f"- Gói SQLite có `realbugs.json`: {rb['entries']} lỗi logic SQLite do SQLancer tìm (2019–2020); {rb['run']} chạy được,"
  f" {rb['bug_test_reproduces']} tái hiện bằng test của báo cáo lỗi, **{len(rb['detected'])} lỗi bị một cặp của gói phát hiện**"
  f" ({rb['cells'].get('detect', 0)} lượt phát hiện, {rb['cells'].get('na', 0)} lượt không chạy được trên bản cũ).")
for d in ("SQLite", "DuckDB"):
    c = S["sqlancer"][d]
    w(f"- Danh sách bug SQLancer, {d}: {c['entries']} mục, {c['fixed']} đã sửa, {c['fixed_logic']} lỗi logic đã sửa,"
      f" theo năm {c['fixed_by_year']}.")
w(f"- Danh sách SQLancer tải về: {FETCH}\n")

w("## 3. Hồ sơ mutant\n")
w("| Gói | Mutant (quần thể) | Bị giết | Tập kill khác nhau | Tối thiểu | Bị bao hàm | 2 toán tử lớn nhất | Không chạy tới | Phân biệt được (k=25) |")
w("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
for s in SUBJ:
    p = P[s]
    pop = p["population"] or p["mutants"]
    w(f"| {NAME[s]} | {p['mutants']} ({pop}) | {p['killed']} | {p['distinct_kill_sets']} | {p['minimal_sets']} |"
      f" {pc(p['subsumed_share_of_killed'])} | {pc(p['top2_operator_share'])} | {p['unreached']} |"
      f" {p['discriminating']['k25']['between']} |")
w("\nToán tử theo gói: `results/profile/operators.csv`; độ khó từng mutant và lỗi cài tay: `results/profile/difficulty_<gói>.csv`.\n")

w("## 4. Kết luận có đổi khi đổi đáp án không\n")
k = S["sensitivity"]["tcas"]
w(f"Bộ test {k['k']} cặp hợp lệ, seed 0 (cùng cách bốc với Nhóm 2). Cross: {k['suites_cross']} bộ từ mọi cặp; within:"
  f" {k['suites_per_mr']} bộ trong mỗi MR, τ lấy trung bình theo MR. 11 thước đo tính bằng `mteval`; Kendall τ-b,"
  f" bootstrap {k['boot']} lần, Δτ so với C_stmt (ghép cặp).\n")
ok = sum(1 for o in XC.values() for m in o.values() if m["match"])
tot = sum(len(o) for o in XC.values())
w(f"Đối chiếu Nhóm 2 (báo cáo Q1–Q3, 29/11): 100 bộ đầu của thiết kế cross trùng các bộ của họ; τ của D_info, D_exec so với"
  f" MS_mt khớp {ok}/{tot} số của báo cáo (`results/crosscheck_nhom2.json`).\n")
for design in ("cross", "within"):
    w(f"**Thiết kế {design}**\n")
    w("| Đáp án | τ với G1 (trung vị các gói) | Xếp hạng thước đo giống G1 (trung vị) | MC_line hơn C_stmt (số gói) |")
    w("|---|---:|---:|---|")
    for g, lab in GT.items():
        a = S["agreement"][design].get(g, {})
        w(f"| {lab} | {'1' if g == 'G1_MS_mt' else f(a.get('gt_tau_with_G1_median'))} |"
          f" {'1' if g == 'G1_MS_mt' else f(a.get('ranking_tau_median'))} | {tally(S['claims'][design][g]['mc_line_beats_stmt'])} |")
    w("")
w("Δτ = τ(MC_line) − τ(C_stmt) theo gói (cross), [khoảng tin cậy 95%]:\n")
w("| Gói | Đứng đầu với G1 | G1 | G2 | G6 | G8 |")
w("|---|---|---|---|---|---|")
for s in SUBJ:
    d = S["sensitivity"][s]["designs"]["cross"]["gt"]

    def cell(g):
        v = d.get(g, {})
        if not v.get("defined"):
            return "—"
        m = v["metrics"]["MC_line"]
        return f"{f(m['dtau'])} [{f(m['dlo'])}; {f(m['dhi'])}]"
    w(f"| {NAME[s]} | {d['G1_MS_mt']['top'][0]} | {cell('G1_MS_mt')} | {cell('G2_MS_min')} | {cell('G6_MS_opbal')} | {cell('G8_FD_seeded')} |")
w("\nĐầy đủ (mọi thước đo, mọi đáp án, cả hai thiết kế): `results/sensitivity/sensitivity_long.csv`, `sens_<gói>.json`.\n")

w("## 5. Sự cố trong lúc chạy\n")
w("- Bản đầu của `gt_sensitivity.py` tạo lại bộ sinh số ngẫu nhiên cho mỗi bộ test của thiết kế cross (mọi bộ giống nhau);"
  " phát hiện khi chạy thử (mọi đáp án không đổi giữa các bộ), sửa trước khi chạy thật.")
w("- Chỉ gói tcas có trường `cxx_default`; các gói SIR khác suy từ tên toán tử theo tài liệu Mull (cxx_default ="
  " increment + arithmetic + comparison + boundary). Trên tcas, cách suy khớp trường của gói ở mọi mutant. Lần chạy"
  " đầu của 5 gói SIR (chưa có G5) bị dừng và chạy lại; kết quả dùng là lần chạy lại.")
w("- Phân loại tự động lỗi cài tay đọc nhầm chú thích `/* ... */` thành mã; sửa script để bỏ chú thích, rồi đọc lại"
  " từng diff để gán nhãn tay (`scripts/seeded_labels.py`).\n")
w("## 6. Câu hỏi mở\n")
w("- Nhóm có chọn phương án B (sinh cặp trên bản lỗi thật SQLite/DuckDB) không? Cần thời gian máy và người.")
w("- Khi so SIR với DBMS (RQ2), Nhóm 2 có tính lại SIR chỉ với mutant cxx_default không?")
w("- README của repo ghi gói SQLite không có dữ liệu lỗi thật, nhưng gói 1.0.2 có `realbugs.json`: nên sửa README.\n")
w("## 7. Các file\n")
w("| Thư mục | Nội dung |")
w("|---|---|")
w("| `scripts/` | `run_bias.sh` (chạy mọi bước trong image), `mutant_profile.py`, `seeded_diffs.py`, `seeded_labels.py`,"
  " `gt_sensitivity.py`, `crosscheck_nhom2.py`, `summarize_bias.py`, `show_sens.py`, `make_readme.py` |")
w("| `results/profile/` | Hồ sơ mutant và lỗi cài tay từng gói |")
w("| `results/seeded/` | Diff và nhãn của 122 bản lỗi cài tay |")
w("| `results/sensitivity/` | Kết quả chấm lại theo 8 đáp án (json, csv, điểm từng bộ test .npz) |")
w("| `results/summary.json` | Mọi con số mà README và báo cáo Word dùng |")
w("| `logs/` | Log các lần chạy |")
w("| `core/` | Danh sách phần lõi từ lần chạy lại ổn định 28/11 (`mutant_filter_<gói>.json`) |")
w("| `SHA256SUMS` | Mã băm của mọi file |")
open(os.path.join(RUN, "README.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("README.md written,", len(L), "lines")
