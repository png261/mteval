"""Criterion (2) for the large systems: do kill results repeat? Re-run a seeded sample of (mutant, pair) cells with the
plain Mull binary and the artifact harness (mull_km.run_pair, no fork-server) and compare the verdict with the stored
kill record (which was produced by the fork-server). Read-only on OUT. Runs inside dc_<subject> with SUBJ set.
usage: stab_large.py MULL_CODE_DIR OUT N   -> JSON on stdout"""
import collections, json, os, random, sys

sys.path.insert(0, sys.argv[1])
import mull_km as mk  # noqa: E402

OUT, N = os.path.abspath(sys.argv[2]), int(sys.argv[3])
pairs = {p["id"]: p for p in mk.load_pairs(OUT)}
if os.environ.get("VALID"):  # clean.json of the package source: sample only valid pairs (Z3: SAE pairs are invalid)
    ok = {int(k) for k, v in json.load(open(os.environ["VALID"])).items() if v["status"] == "pass"}
    pairs = {k: v for k, v in pairs.items() if k in ok}
recs = {}
killed, surv = [], []
for f in sorted(os.listdir(f"{OUT}/mutants"), key=lambda x: int(x.split(".")[0])):
    r = json.load(open(f"{OUT}/mutants/{f}"))
    recs[r["k"]] = r
    kset, bad = set(r["killed"]), set(r["crashed"]) | set(r["timedout"])
    killed += [(r["k"], p) for p in r["killed"] if p in pairs]
    surv += [(r["k"], p) for p in r["reached"] if p not in bad and p not in kset and p in pairs]
rng = random.Random(2026)
SH, NSH = map(int, os.environ.get("SHARD", "0/1").split("/"))  # same seeded sample in every shard, cell i goes to shard i % NSH
res, miss = collections.Counter(), []
for label, cells in (("killed", killed), ("survived", surv)):
    for i, (k, pid) in enumerate(rng.sample(cells, min(N, len(cells)))):
        if i % NSH != SH:
            continue
        r = mk.run_pair(pairs[pid], recs[k]["id"])
        got = "killed" if r["fail"] else "survived"
        res[f"{label}->{got}"] += 1
        if got != label:
            again = [mk.run_pair(pairs[pid], recs[k]["id"]) for _ in range(3)]
            miss.append({"k": k, "op": recs[k]["op"], "line": recs[k]["line"], "pair": pid, "stored": label, "st": r["st"],
                         "rerun3x": ["killed" if x["fail"] else "survived" for x in again]})
        print(f"{label} {i + 1} k{k} p{pid} -> {got} {r['st']}", file=sys.stderr, flush=True)
print(json.dumps({"out": OUT, "cells_killed": len(killed), "cells_survived": len(surv), "rerun": dict(res), "miss": miss}))
