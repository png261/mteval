"""Kiểm tra hai cột MS_mt_rel_strict và MS_mt_min. Chỉ đọc, chỉ dùng thư viện chuẩn.

  python check_ms.py <thư mục scores>                 # 99 tệp <hệ thống>/s<seed>_k<k>_m<m>.csv.gz
  python check_ms.py <scores_main_k100.csv.gz>        # bản gộp k = 100 trong kho môn học
"""
import collections, csv, gzip, math, sys
from pathlib import Path

COLS = ["MS_mt_rel_strict", "MS_mt_min"]
SUBJECTS = {s: 3 for s in "print_tokens print_tokens2 replace schedule schedule2 tcas totinfo z3".split()}
SUBJECTS.update(duckdb=6, grep=6, sqlite=6)
SEEDS, KS = (42, 1337, 2026), (25, 50, 100)


def read(p):
    with gzip.open(p, "rt", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(path):
    path, issues, groups = Path(path), [], {}
    if path.is_dir():
        for s, m in SUBJECTS.items():
            for seed in SEEDS:
                for k in KS:
                    p = path / s / f"s{seed}_k{k}_m{m}.csv.gz"
                    if p.exists():
                        groups[(s, seed, k)] = read(p)
                    else:
                        issues.append(f"thiếu tệp {s}/{p.name}")
        want_files = 99
    else:
        for r in read(path):
            groups.setdefault((r["subject"], int(r["seed"]), int(r["k"])), []).append(r)
        want_files = 33
    print(f"nhóm (tệp): {len(groups)}/{want_files}, dòng: {sum(map(len, groups.values()))}")
    for key, rows in sorted(groups.items()):
        name = "%s s%s k%s" % key
        missing = [c for c in COLS + ["subject", "seed", "k", "m", "suite_id"] if c not in rows[0]]
        if missing:
            issues.append(f"{name}: thiếu cột {missing}")
            continue
        if sorted(int(r["suite_id"]) for r in rows) != list(range(100)):
            issues.append(f"{name}: suite_id không đủ 0..99")
        if any((r["subject"], int(r["seed"]), int(r["k"]), int(r["m"])) != (*key, SUBJECTS[key[0]]) for r in rows):
            issues.append(f"{name}: khóa trong tệp không khớp đường dẫn")
        for c in COLS:
            v = [float(r[c] or "nan") for r in rows]
            if not all(math.isfinite(x) and 0 <= x <= 1 for x in v):
                issues.append(f"{name}: {c} có giá trị trống hoặc ngoài [0,1]")
            elif len(set(v)) == 1:
                issues.append(f"{name}: {c} là hằng số ({v[0]}), Kendall không xác định")
    if groups:
        print(f"{'hệ thống':14s}" + "".join(f"{c + ' min..max (số giá trị)':>44s}" for c in COLS))
        for s in SUBJECTS:
            rows = [r for (sub, _, _), g in groups.items() if sub == s for r in g]
            if rows:
                cells = []
                for c in COLS:
                    v = [float(r[c]) for r in rows if r.get(c)]
                    cells.append(f"{min(v):.4f}..{max(v):.4f} ({len(set(v))})" if v else "-")
                print(f"{s:14s}" + "".join(f"{x:>44s}" for x in cells))
    print(f"vấn đề: {len(issues)}")
    for i in issues:
        print(" -", i)
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
