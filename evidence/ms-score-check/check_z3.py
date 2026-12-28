import sys, os
from pathlib import Path
kdir, full, data, D = sys.argv[1:5]
sys.path[:0] = [kdir, full]
import recompute_ms as R, common, make_suites
pkg = R.find_package(data, "z3"); common.subject_dir = lambda _n: Path(pkg)
rows, _ = make_suites.build("z3", common.SEEDS, common.KS, common.N_SUITES)
for label, excl, folder, ms in (("z3_scores_96, bo SAE, m=3", {"z3": {"sae"}}, f"{D}/z3_scores_96/z3", (3,)),
                                ("scores/z3, TINH CA SAE, m=1..3", {}, f"{D}/scores/z3", (1, 2, 3))):
    R.EXCLUDED_MRS = excl
    kills, _ = R.load_kills(pkg, "z3")
    killable = [s for s in kills if s]; minimal = R.minimal_set(kills)
    cache, n, worst = {}, 0, 0.0
    for r in rows:
        if r["m"] not in ms: continue
        key = (r["seed"], r["k"], r["m"])
        if key not in cache:
            cache[key] = {int(x["suite_id"]): x for x in __import__("csv").DictReader(
                __import__("gzip").open(f"{folder}/s{key[0]}_k{key[1]}_m{key[2]}.csv.gz", "rt"))}
        g = cache[key][r["suite_id"]]; idx = set(r["idx"])
        for c, pool in zip(R.COLS, (killable, minimal)):
            worst = max(worst, abs(float(g[c]) - sum(1 for x in pool if x & idx) / len(pool)))
        assert g["mrs"] == "+".join(r["mrs"])
        n += 1
    print(f"{label}: tep={len(cache)} dong={n} giet_duoc={len(killable)} toi_thieu={len(minimal)} lech_max={worst:.2e}")
