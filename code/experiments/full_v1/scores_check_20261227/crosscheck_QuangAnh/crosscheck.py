"""Independent cross-check of the 99 primary full_v1 score files (M4-M5, task 3). Read-only.

This is NOT the advisor's V1.1 tool. Kendall tau-b is re-implemented here with the standard
library, then compared with scipy and with the published results/meta/tau_all.csv.

    python -I crosscheck.py <scores dir> <full_v1/results dir of origin/main> <out dir>
"""
import csv, gzip, hashlib, math, sys
from collections import Counter
from pathlib import Path

from scipy.stats import kendalltau

SCORES, RESULTS, OUT = map(Path, sys.argv[1:4])
M = {s: 6 for s in ("duckdb", "grep", "sqlite")}
M.update({s: 3 for s in ("print_tokens", "print_tokens2", "replace", "schedule", "schedule2", "tcas", "totinfo", "z3")})
CRIT, GTS = ("C_branch", "MTcov"), ("MS_mt_rel_strict", "MS_mt_min")
GT_COLS = ("MS_mt_rel_strict", "MS_mt_rel", "MS_mt", "MS_mt_min")
TOL = 1e-6


def rows_of(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def tau_b(x, y):
    n, num, tx, ty = len(x), 0, 0, 0
    for i in range(n):
        for j in range(i + 1, n):
            a = (x[i] > x[j]) - (x[i] < x[j])
            b = (y[i] > y[j]) - (y[i] < y[j])
            num += a * b
            tx += a == 0
            ty += b == 0
    n0 = n * (n - 1) // 2
    den = math.sqrt((n0 - tx) * (n0 - ty))
    return num / den if den else float("nan")


def write(name, header, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


published = {}
for r in csv.DictReader(open(RESULTS / "meta" / "tau_all.csv", encoding="utf-8")):
    s, k, m = r["subject"], int(r["k"]), int(r["m"])
    if m == M.get(s) and r["metric"] in CRIT and r["gt"] in GTS:
        published[s, int(r["seed"]), k, r["gt"], r["metric"]] = float(r["tau"] or "nan")

issues, manifest, taus, data, mr_sets = [], [], [], {}, {}
for s, m in M.items():
    for seed in (42, 1337, 2026):
        for k in (25, 50, 100):
            rel = f"{s}/s{seed}_k{k}_m{m}.csv.gz"
            path = SCORES / rel
            if not path.is_file():
                issues.append((rel, "missing file"))
                continue
            rows = rows_of(path)
            data[s, seed, k] = rows
            manifest.append((rel, hashlib.sha256(path.read_bytes()).hexdigest(), len(rows)))
            need = ("subject", "seed", "k", "m", "suite_id", "mrs") + CRIT + GTS
            absent = [c for c in need if c not in rows[0]]
            if absent:
                issues.append((rel, f"missing columns {absent}"))
                continue
            if sorted(int(r["suite_id"]) for r in rows) != list(range(100)):
                issues.append((rel, "suite_id is not 0..99 once each"))
            if any((r["subject"], r["seed"], r["k"], r["m"]) != (s, str(seed), str(k), str(m)) for r in rows):
                issues.append((rel, "subject/seed/k/m differ from the path"))
            sets = {frozenset(r["mrs"].split("+")) for r in rows}
            if len(sets) != 1 or len(next(iter(sets))) != m:
                issues.append((rel, "mrs is not the same full set of m MRs in every row"))
            mr_sets.setdefault(s, set()).update(sets)
            col = {c: [float(r[c]) if r[c] else float("nan") for r in rows] for c in CRIT + GTS}
            for c, v in col.items():
                if not all(math.isfinite(a) and 0 <= a <= 1 for a in v):
                    issues.append((rel, f"{c}: value not finite or outside [0,1]"))
                elif len(set(v)) == 1:
                    issues.append((rel, f"{c}: constant"))
            for gt in GTS:
                for c in CRIT:
                    mine = tau_b(col[c], col[gt])
                    ref = float(kendalltau(col[c], col[gt]).statistic)
                    pub = published.get((s, seed, k, gt, c), float("nan"))
                    ties = sum(n * (n - 1) // 2 for n in Counter(col[c]).values())
                    ok_ref, ok_pub = abs(mine - ref) < TOL, abs(mine - pub) < TOL
                    taus.append((s, seed, k, m, gt, c, ties, repr(mine), repr(ref), repr(pub),
                                 f"{abs(mine - pub):.3g}", ok_ref, ok_pub))
    if len(mr_sets.get(s, ())) != 1:
        issues.append((s, "MR set differs between files of the system"))

# which run: compare every k = 100 file with the published per-suite scores
main = {(r["subject"], int(r["seed"]), int(r["suite_id"])): r for r in rows_of(RESULTS / "scores_main_k100.csv.gz")}
diff, compared = Counter(), Counter()
for (s, seed, k), rows in data.items():
    if k != 100:
        continue
    for r in rows:
        p = main[s, seed, int(r["suite_id"])]
        for c in p:
            if c in r and c not in ("subject", "seed", "suite_id", "k", "m", "mrs"):
                a, b = float(r[c] or "nan"), float(p[c] or "nan")
                compared[s, c] += 1
                if not (abs(a - b) < 1e-9 or (math.isnan(a) and math.isnan(b))):
                    diff[s, c] += 1

write("manifest.csv", ("relative_file", "sha256", "rows"), manifest)
write("issues.csv", ("file", "issue"), issues)
write("mr_sets.csv", ("subject", "m", "mrs"), [(s, M[s], "+".join(sorted(next(iter(v))))) for s, v in mr_sets.items()])
write("tau_check.csv", ("subject", "seed", "k", "m", "gt", "criterion", "criterion_tied_pairs", "tau_b", "tau_b_scipy",
                        "tau_b_published", "abs_diff_published", "ok_scipy", "ok_published"), taus)
write("vs_published_k100.csv", ("subject", "column", "suites", "suites_different"),
      [(s, c, n, diff[s, c]) for (s, c), n in sorted(compared.items())])

print("files", len(manifest), "rows", sum(x[2] for x in manifest), "coefficients", len(taus), "issues", len(issues))
for i in issues[:20]:
    print("  ", i)
print("tau vs scipy ok", sum(t[11] for t in taus), "| vs published ok", sum(t[12] for t in taus))
bad = [t for t in taus if not t[12]]
print("mismatch by (subject, gt):", Counter((t[0], t[4]) for t in bad))
print("max diff by subject:", {s: max(float(t[10]) for t in bad if t[0] == s) for s in {t[0] for t in bad}})
print("k100 columns compared", sorted({c for _, c in compared}))
print("k100 differences", dict(diff))
