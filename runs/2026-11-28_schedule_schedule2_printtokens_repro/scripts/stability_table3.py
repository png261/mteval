"""Print the README result table (Markdown, Vietnamese number format) from results/stability_<prog>.json.
Same as ../../2026-11-28_kill_stability/scripts/stability_table.py, with the programs as arguments.
usage: stability_table3.py RESULTS_DIR PROG:LABEL ...   (e.g. schedule:schedule schedule2:schedule2 printtokens:print_tokens)"""
import json
import os
import sys

D = sys.argv[1]
PROGS = [tuple(a.split(":", 1)) for a in sys.argv[2:]]
S = {p: json.load(open(os.path.join(D, f"stability_{p}.json"))) for p, _ in PROGS}


def vi(x):
    return f"{x:,}".replace(",", ".")


def num(x, d):
    return f"{x:.{d}f}".replace(".", ",")


def pct(x, d=2):
    return "–" if x is None else num(100 * x, d) + "%"


def names(xs, pre=""):
    return ", ".join(f"{pre}{x}" for x in xs) if xs else "không có"


def mutants(s):
    sk = s["units"].get("skipped_mutants") or []
    return f"{vi(s['units']['mutants'])} / {vi(s['units']['mutants_expected'])}" + (f" (không chạy lại {names(sk, 'm')})" if sk else "")


def raw_ok(s):
    return f"{vi(s['checks']['mutants_raw_equals_package'])} / {vi(s['units']['mutants_expected'])}"


def unstable(s):
    m = s["mutants"]
    return f"**{vi(m['unstable_cells'])}** ({pct(m['unstable_share'], 3)})"


def letters(s):
    return ", ".join(f"{k} {vi(v)}" for k, v in s["mutants"]["letters_in_unstable_cells"].items()) or "–"


def status(s):
    m = s["mutant_status"]
    return " / ".join(vi(m[k]) for k in ("killed_pipeline", "killed_stable", "killed_in_some_run"))


def depends(s):
    return names(s["mutant_status"]["status_depends_on_unstable_cells"], "m")


def zenodo(s):
    z = s["vs_zenodo"]
    return f"{vi(z['differing_cells'])} / {vi(z['flagged_unstable'])} ({pct(z['share_flagged'], 1)})"


def ms_diff(s):
    m = s["suite_ms"]
    return f"{num(100 * m['max_abs_diff'], 2)} / {num(100 * m['mean_abs_diff'], 2)}"


def tau(s):
    t = s["suite_ms"]["kendall_tau_b_all_vs_stable"]
    return "–" if t is None else num(t, 4)


def fault_cells(s):
    f = s["faults"]
    return f"{vi(f['cells_rerun'])} / {vi(f['unstable_cells'])}"


def fault_unstable(s):
    return names(sorted(v for v in s["per_fault_unstable"] if v != "orig"))


def fault_depends(s):
    return names(s["fault_detection_depends_on_unstable"])


def orig(s):
    o = s["orig_control"]
    return f"{vi(o['cells_rerun'])} / {vi(o['unstable_cells'])} / {vi(o['kills_pipeline'])}"


rows = [
    ("Mutant đã chạy lại / tổng", mutants),
    ("Mutant có file thô khớp gói tạo lại (kill, crash, timeout)", raw_ok),
    ("Ô kill đã chạy lại", lambda s: vi(s["mutants"]["cells_rerun"])),
    ("Ô timeout không chạy lại", lambda s: vi(s["mutants"]["timeout_cells_not_rerun"])),
    ("**Ô kill không ổn định**", unstable),
    ("Mutant có ô không ổn định", lambda s: vi(s["mutants"]["units_with_unstable"])),
    ("Các kết quả gặp trong ô không ổn định", letters),
    ("Mutant bị giết: theo pipeline / ở mọi lần chạy / ít nhất 1 lần", status),
    ("Mutant mà việc bị giết hay không phụ thuộc ô không ổn định", depends),
    ("Ô lệch với gói Zenodo / trong đó đã bị đánh dấu không ổn định", zenodo),
    (f"MS của {'/'.join(sorted({str(S[p]['suite_ms']['suites']) for p, _ in PROGS}))} bộ test gốc, chênh lớn nhất / trung bình (điểm %)", ms_diff),
    ("Kendall τ_b giữa thứ hạng MS (mọi kill so với kill ổn định)", tau),
    ("Bản lỗi SIR đã chạy lại", lambda s: vi(s["units"]["fault_versions"])),
    ("Ô bản lỗi: đã chạy lại / không ổn định", fault_cells),
    ("Bản lỗi có ô không ổn định", fault_unstable),
    ("Bản lỗi mà việc bị phát hiện hay không phụ thuộc ô không ổn định", fault_depends),
    ("Chương trình gốc (đối chứng): ô chạy lại / không ổn định / kill", orig),
]


def table(rows, data):
    print("| Mục | " + " | ".join(n for _, n in PROGS) + " |")
    print("|---|" + "---|" * len(PROGS))
    for name, f in rows:
        print(f"| {name} | " + " | ".join(f(data[p]) for p, _ in PROGS) + " |")


table(rows, S)

# mutant-level filter (mutant_filter.py): mutants with an unstable cell, then mutants with a timeout, then the rest
F = {p: json.load(open(os.path.join(D, f"mutant_filter_{p}.json"))) for p, _ in PROGS}


def group(g):
    return lambda f: f"{vi(f[g]['mutants'])} / {vi(f[g]['identical_to_zenodo'])}"


def killed(g):
    return lambda f: f"{vi(f[g]['killed_rebuilt'])} / {vi(f[g]['killed_zenodo'])}"


print()
table([("Mutant / trùng Zenodo (kill, crash, timeout, cờ dừng)", lambda f: f"{vi(f['mutants'])} / {vi(f['identical_to_zenodo'])}"),
       ("1. Có ô không ổn định: số mutant / trùng Zenodo", group("unstable")),
       ("2. Không có ô không ổn định nhưng có timeout (ở gói tạo lại hoặc gói Zenodo)", group("timeout_not_unstable")),
       ("**3. Còn lại: số mutant / trùng Zenodo**", group("rest")),
       ("Nhóm 3, mutant bị giết: gói tạo lại / gói Zenodo", killed("rest")),
       ("Nhóm 1, mutant bị giết: gói tạo lại / gói Zenodo", killed("unstable"))], F)
