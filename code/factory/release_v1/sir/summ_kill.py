import json, collections, os, sys
os.chdir(sys.argv[1])
P = json.load(open("pairs.json")); cl = json.load(open("clean.json")); M = json.load(open("mutants_all.json"))
D = {m["id"] for m in json.load(open("mutants_cxx_default.json"))} if os.path.exists("mutants_cxx_default.json") else set()
print("clean", collections.Counter(v["status"] for v in cl.values()))
mr = {p["id"]: p["mr"] for p in P}
res = [(m, json.load(open(f"mutants/{m['k']}.json"))) for m in M if os.path.exists(f"mutants/{m['k']}.json")]
print("mutants run", len(res), "/", len(M))
k = [m for m, r in res if r["killed"]]
print("killed (any pair)", len(k), "| cxx_default killed", sum(1 for m in k if m["id"] in D), "/", len(D))
print("reached-any", sum(1 for m, r in res if r["reached"]), "| crash-only", sum(1 for m, r in res if r["crashed"] and not r["killed"]),
      "| with timeouts", sum(1 for m, r in res if r["timedout"]))
for x in sorted(set(mr.values())):
    kk = sum(1 for m, r in res if any(mr[p] == x for p in r["killed"]))
    print(f"{x}: MS = {kk}/{len(M)} = {kk/len(M):.3f} | killing pairs {sum(sum(1 for p in r['killed'] if mr[p]==x) for m,r in res)}")
s = sorted(len(r["killed"]) for m, r in res if r["killed"])
print("kill-set size min/med/max", s[0], s[len(s)//2], s[-1])
print("kill set == reached set:", sum(1 for m, r in res if r["killed"] and set(r["killed"]) == set(r["reached"])),
      "| distinct kill sets", len({tuple(sorted(r["killed"])) for m, r in res if r["killed"]}))
