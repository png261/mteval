"""Compare two raw sir_pipeline.py directories (an earlier run A and this rebuild B): files byte by byte, then mutant by
mutant and cell by cell (cell = mutant x pair reached in both runs; verdict K killed, C crash, T timeout, S survived).
Files missing in either directory are reported as missing (e.g. a level-B run that only has coverage).
usage: raw_compare.py DIR_A DIR_B OUT_JSON"""
import hashlib
import json
import os
import sys
from collections import Counter

A, B, OUT = sys.argv[1:4]


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def jl(p):
    return json.load(open(p))


def tree(d):
    return {os.path.relpath(os.path.join(dp, f), d): sha(os.path.join(dp, f)) for dp, _, fs in os.walk(d) for f in fs} if os.path.isdir(d) else None


res = {"a": A, "b": B, "files": {}}
for f in ("pairs.json", "gen_stats.json", "cov_meta.json", "cov.jsonl", "clean.json", "mutants_all.json"):
    pa, pb = os.path.join(A, f), os.path.join(B, f)
    res["files"][f] = "missing" if not (os.path.exists(pa) and os.path.exists(pb)) else "same" if sha(pa) == sha(pb) else "different"
ta, tb = tree(os.path.join(A, "fu")), tree(os.path.join(B, "fu"))
res["files"]["fu/"] = "missing" if ta is None or tb is None else "same" if ta == tb else f"different ({sum(1 for k in set(ta) | set(tb) if ta.get(k) != tb.get(k))} files)"
if res["files"]["cov.jsonl"] == "different":
    ca = {json.loads(x)["id"]: x for x in open(os.path.join(A, "cov.jsonl"))}
    cb = {json.loads(x)["id"]: x for x in open(os.path.join(B, "cov.jsonl"))}
    res["cov_pairs_differing"] = sorted(k for k in set(ca) | set(cb) if ca.get(k) != cb.get(k))
if res["files"]["clean.json"] == "different":
    la, lb = jl(os.path.join(A, "clean.json")), jl(os.path.join(B, "clean.json"))
    res["clean_differing"] = {k: [la.get(k), lb.get(k)] for k in sorted(set(la) | set(lb)) if la.get(k) != lb.get(k)}

ma, mb = os.path.join(A, "mutants"), os.path.join(B, "mutants")
if os.path.isdir(ma) and os.path.isdir(mb):
    ra = {f[:-5]: jl(os.path.join(ma, f)) for f in os.listdir(ma)}
    rb = {f[:-5]: jl(os.path.join(mb, f)) for f in os.listdir(mb)}

    def letter(r, p):
        return "K" if p in r["killed"] else "C" if p in r["crashed"] else "T" if p in r["timedout"] else "S"

    def key(r):
        return tuple(sorted(r[x]) for x in ("reached", "killed", "crashed", "timedout")) + (bool(r.get("aborted_after_timeouts")),)

    same, trans, differ = 0, Counter(), {}
    for k in sorted(set(ra) & set(rb), key=int):
        a, b = ra[k], rb[k]
        if key(a) == key(b):
            same += 1
            continue
        ab = (bool(a.get("aborted_after_timeouts")), bool(b.get("aborted_after_timeouts")))
        cells = set(a["reached"]) & set(b["reached"])
        t = Counter(f"{letter(a, p)}->{letter(b, p)}" for p in cells if letter(a, p) != letter(b, p))
        differ[k] = {"aborted": ab, "reached": [len(a["reached"]), len(b["reached"])], "killed": [len(a["killed"]), len(b["killed"])],
                     "transitions": dict(t.most_common())}
        if not any(ab):
            trans.update(t)
    res["mutants"] = {"a": len(ra), "b": len(rb), "common": len(set(ra) & set(rb)), "same": same, "differ": len(differ),
                      "killed_a": sum(1 for r in ra.values() if r["killed"]), "killed_b": sum(1 for r in rb.values() if r["killed"]),
                      "aborted_a": sum(1 for r in ra.values() if r.get("aborted_after_timeouts")),
                      "aborted_b": sum(1 for r in rb.values() if r.get("aborted_after_timeouts"))}
    res["cell_transitions_not_aborted"] = dict(trans.most_common())
    res["differ"] = differ
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "differ"})[:2500])
