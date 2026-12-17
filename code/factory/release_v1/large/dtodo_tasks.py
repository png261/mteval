"""Unit lists for rerun_cells.py from a published large-system package (DATASET_TODO_v2 items 1, 5, 15).
usage: dtodo_tasks.py PKG_SUBJECT_DIR SUBJ OUT_DIR      (PKG_SUBJECT_DIR holds clean.json, pairs.json, mutants/m<mid>.json)
  <subj>_d1.jsonl   item 1 (DuckDB only): crash cells on valid pairs whose first run took >= 0.5 s (a side cannot reach the
                    8 GB limit faster; the rest are kept as crash), one run, units of <= 50 cells or ~30 min, longest first
  <subj>_d5.jsonl   item 5: 500 strict kill cells (kill, no crash, no timeout, valid pair), spread evenly over the MRs, 3 runs
  <subj>_d15.jsonl  item 15: 500 valid pairs on the original program, spread evenly over the MRs, 5 runs
Seed 2026. Standard library only (runs on the build server).
"""
import glob
import json
import os
import random
import sys
from collections import defaultdict

PKG, SUBJ, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
N, SEED, MIN_T, CHUNK, CHUNK_T = 500, 2026, 0.5, 50, 1800
valid = {int(k) for k, v in json.load(open(f"{PKG}/clean.json")).items() if v["status"] == "pass"}
mr = {p["id"]: p["mr"] for p in json.load(open(f"{PKG}/pairs.json"))}
muts = [json.load(open(f)) for f in glob.glob(f"{PKG}/mutants/m*.json")]
muts.sort(key=lambda m: m["mid"])


def even_sample(items, key, n, rng):
    """n items spread evenly over key(item); a group with too few gives its share to the others."""
    groups = defaultdict(list)
    for x in items:
        groups[key(x)].append(x)
    out, left = [], n
    for i, g in enumerate(sorted(groups, key=lambda g: len(groups[g]))):
        take = min(len(groups[g]), left // (len(groups) - i))
        out += rng.sample(groups[g], take)
        left -= take
    return out


def units(cells, prefix, repeat, t_of=None):
    """cells: [(mutant id or None, pid)] -> units grouped by mutant, <= CHUNK cells and ~CHUNK_T s of first-run time."""
    by = defaultdict(list)
    for m, pid in cells:
        by[m].append(pid)
    chunks = []
    for m, pids in by.items():
        cur, est = [], 0.0
        for pid in sorted(pids):
            t = t_of(m, pid) if t_of else 0.0
            if cur and (len(cur) >= CHUNK or est + t > CHUNK_T):
                chunks.append((m, cur, est))
                cur, est = [], 0.0
            cur.append(pid)
            est += t
        chunks.append((m, cur, est))
    return [{"id": f"{prefix}_{i}", "mutant": m, "pids": p, "repeat": repeat, "est_s": round(e, 1)}
            for i, (m, p, e) in enumerate(chunks)]


def dump(name, us, longest_first=False):
    if longest_first:
        us.sort(key=lambda u: -u["est_s"])
    with open(os.path.join(OUT, f"{SUBJ}_{name}.jsonl"), "w") as f:
        f.writelines(json.dumps(u) + "\n" for u in us)
    cells = sum(len(u["pids"]) for u in us)
    print(f"{SUBJ}_{name}: {len(us)} units, {cells} cells, est {sum(u['est_s'] for u in us) / 3600:.1f} h (first run)")


os.makedirs(OUT, exist_ok=True)
times = {m["id"]: {int(k): v for k, v in m.get("t", {}).items()} for m in muts}
if SUBJ == "duckdb":
    d1 = [(m["id"], p) for m in muts for p in m["crashes"] if p in valid and times[m["id"]].get(p, 0) >= MIN_T]
    dump("d1", units(d1, "d1", 1, lambda m, p: times[m][p]), longest_first=True)
strict = [(m["id"], p) for m in muts for p in set(m["kills"]) - set(m["crashes"]) - set(m["timedout"]) if p in valid]
d5 = even_sample(sorted(strict), lambda c: mr[c[1]], N, random.Random(SEED))
dump("d5", units(d5, "d5", 3, lambda m, p: times[m].get(p, 0.0)))
d15 = even_sample(sorted(valid), lambda p: mr[p], N, random.Random(SEED))
dump("d15", units([(None, p) for p in d15], "d15", 5))
