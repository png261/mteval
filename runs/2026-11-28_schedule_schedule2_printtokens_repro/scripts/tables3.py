"""Print the README result table (Markdown, Vietnamese number format) of the rebuilt packages vs the Zenodo packages,
from the files in RESULTS_DIR: summary_<p><tag>.json, cmp_ref_vs_<p><tag>.json, kill_diff_<p><tag>.json,
cell_agreement_<p><tag>.json, mteval_audit_<p><tag>_new.json, mteval_audit_<p>_ref.json, checkA_<p><tag>_new.txt,
meta_diff_ref_vs_<p><tag>.json.
A cell shows the rebuilt value; "(Zenodo x)" follows when the Zenodo package has another value.
usage: tables3.py RESULTS_DIR PROG:TAG:LABEL ...   (TAG may be empty, e.g. schedule::schedule schedule2:_r100:"schedule2 (1,00)")"""
import json
import os
import sys

D = sys.argv[1]
COLS = [tuple(a.split(":", 2)) for a in sys.argv[2:]]


def jl(name):
    return json.load(open(os.path.join(D, name), encoding="utf-8"))


def vi(x):
    return f"{x:,}".replace(",", ".")


def pct(x, d=2):
    return f"{100 * x:.{d}f}".replace(".", ",") + "%"


def num(x, d):
    return f"{x:.{d}f}".replace(".", ",")


def load(p, tag):
    return {"s": jl(f"summary_{p}{tag}.json"), "c": jl(f"cmp_ref_vs_{p}{tag}.json"), "k": jl(f"kill_diff_{p}{tag}.json"),
            "a": jl(f"cell_agreement_{p}{tag}.json"), "an": jl(f"mteval_audit_{p}{tag}_new.json"), "ar": jl(f"mteval_audit_{p}_ref.json"),
            "ck": json.loads(open(os.path.join(D, f"checkA_{p}{tag}_new.txt"), encoding="utf-8").read().strip().splitlines()[-1]),
            "md": {d["field"]: d for d in jl(f"meta_diff_ref_vs_{p}{tag}.json")}}


X = {(p, t): load(p, t) for p, t, _ in COLS}


def diff_files(x, prefix):
    return [f for f in x["c"]["files"]["byte_different"] if f.startswith(prefix)]


def same_file(x, f):
    return f not in x["c"]["files"]["byte_different"]


def vs(new, ref, fmt=vi):
    return fmt(new) if new == ref else f"{fmt(new)} (Zenodo {fmt(ref)})"


def pairs(x):
    g = x["s"]["gen_stats"]
    n = [g[m]["eligible"] for m in ("xie_mr1", "xie_mr2", "xie_mr3")]
    return f"{vi(sum(n))} ({' / '.join(map(vi, n))}); " + ("`pairs.json` trùng byte" if same_file(x, "pairs.json") else "`pairs.json` khác")


def fu(x):
    n = len(diff_files(x, "fu/"))
    return "trùng byte" if n == 0 else f"**{vi(n)} file khác**"


def clean(x):
    c = x["s"]["clean"]
    return f"{vi(c.get('pass', 0))} / {vi(c.get('fail', 0))}; " + ("trùng byte" if same_file(x, "clean.json") else "`clean.json` khác")


def cov(x):
    m, r = x["an"]["metrics"], x["ar"]["metrics"]
    e = x["c"]["content"].get("elements.npz", {})
    d = "trùng byte" if same_file(x, "elements.npz") else f"**{vi(e.get('arrays_different', 0))} mảng khác**"
    return f"{vs(m['n_lines'], r['n_lines'])} / {vs(m['n_branches'], r['n_branches'])} / {vs(m['n_funcs'], r['n_funcs'])}; {d}"


def mutants_same(x):
    k = x["k"]
    s = f"{vi(k['same_kill_data'])} / {vi(k['mutants'])}"
    return s if k["same_kill_data"] == k["mutants"] else f"**{s}**"


def cells(x):
    a = x["a"]
    s = f"{vi(a['cells_agree'])} / {vi(a['cells'])} ({pct(a['agreement'], 2)})"
    return s if a["cells_agree"] == a["cells"] else f"**{s}**"


def trans(x):
    t = x["a"]["transitions_ref_to_new"]
    names = {"killed": "K", "survived": "S", "crash": "C", "timeout": "T"}

    def short(k):
        a, b = k.split("->")
        return f"{names.get(a, a)}→{names.get(b, b)}"
    return ", ".join(f"{short(k)} {vi(v)}" for k, v in sorted(t.items(), key=lambda kv: -kv[1])) or "–"


def killed(x):
    return vs(x["k"]["killed_new"], x["k"]["killed_ref"])


def crashed(x):
    d = x["md"].get("ground_truth.crashed_after")  # meta_diff lists only the fields that differ
    return vi(x["s"]["mutants"]["crashed_any"]) + (f" (Zenodo {vi(d['reference'])})" if d else "")


def aborted(x):
    k = x["k"]
    s = vs(len(k["aborted_new"]), len(k["aborted_ref"]))
    return s + ("; cùng danh sách" if k["aborted_same"] else "; **khác danh sách**")


def kill_cells(x):
    return vs(x["an"]["metrics"]["kill_cells"], x["ar"]["metrics"]["kill_cells"])


def faults(x):
    f, r = x["s"]["faults"], x["s"]["ref"]["seeded_faults"]
    s = vs(f"{f['detected']}/{f['versions']}", f"{r['detected']}/{r['versions']}", str)
    same_list = sorted(f["undetected"]) == sorted(r["undetected"])
    d = diff_files(x, "faults/")
    return s + ("; cùng danh sách" if same_list else "; **khác danh sách**") + ("; `faults/` trùng byte" if not d else
                                                                               f"; ô kill khác ở {', '.join(f[7:-5] for f in d)}")


def ms(x):
    return vs(x["an"]["metrics"]["sample_metrics"]["MS_mt"], x["ar"]["metrics"]["sample_metrics"]["MS_mt"], lambda v: num(v, 4))


def check(x):
    c = x["ck"]
    ok = c["schema"] == "OK" and c["manifest"].endswith("OK") and c["expected_metrics"].endswith("OK")
    return "OK" if ok else f"**{c}**"


def audit(x):
    a, r = x["an"], x["ar"]
    codes = ", ".join(f["check_id"] for f in a["findings"] if f["level"] == "warn")
    strip = lambda d: {k: v for k, v in d.items() if k != "duration_s"}
    if strip(a) == strip(r):
        return f"{a['n_errors']} lỗi, {a['n_warnings']} cảnh báo ({codes or '–'}); giống hệt gói Zenodo"
    flat = lambda m: {f"{k}.{j}" if isinstance(v, dict) else k: (w if isinstance(v, dict) else v)
                      for k, v in m.items() for j, w in (v.items() if isinstance(v, dict) else [(None, v)])}
    fa, fr = flat(a["metrics"]), flat(r["metrics"])
    keys = sorted(k for k in set(fa) | set(fr) if fa.get(k) != fr.get(k))
    same_findings = [(f["check_id"], f["value"]) for f in a["findings"]] == [(f["check_id"], f["value"]) for f in r["findings"]]
    return (f"{a['n_errors']} lỗi, {a['n_warnings']} cảnh báo ({codes or '–'}); "
            + ("cùng cảnh báo với gói Zenodo" if same_findings else "**cảnh báo khác gói Zenodo**")
            + (f"; số đo khác: {', '.join('`' + k + '`' for k in keys)}" if keys else ""))


def files(x):
    f = x["c"]["files"]
    return f"{vi(f['byte_identical'])} / {vi(f['ref'])}"


rows = [
    ("File trùng từng byte với gói Zenodo", files),
    ("Cặp test (MR1 / MR2 / MR3)", pairs),
    ("File follow-up `fu/`", fu),
    ("Cặp hợp lệ / không hợp lệ", clean),
    ("Coverage: dòng / nhánh / hàm; `elements.npz`", cov),
    ("Mutant có kill, crash, timeout giống Zenodo", mutants_same),
    ("Ô (mutant × cặp được chạy tới) cùng kết quả, trừ mutant bị dừng sau 50 timeout", cells),
    ("Ô đổi kết quả (Zenodo → chạy lại)", trans),
    ("Mutant bị giết", killed),
    ("Mutant có crash", crashed),
    ("Mutant dừng sau 50 timeout", aborted),
    ("Ô kill", kill_cells),
    ("Bản lỗi SIR phát hiện được", faults),
    ("MS_mt mẫu của audit", ms),
    ("`check_package.py` (manifest, schema, `expected_metrics`)", check),
    ("`mteval dataset audit`", audit),
]
print("| Mục | " + " | ".join(lab for _, _, lab in COLS) + " |")
print("|---|" + "---|" * len(COLS))
for name, f in rows:
    print(f"| {name} | " + " | ".join(f(X[(p, t)]) for p, t, _ in COLS) + " |")
