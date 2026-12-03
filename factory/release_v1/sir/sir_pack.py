#!/usr/bin/env python3
"""Package a small-tier subject (output of sir_pipeline.py / sir_tcas_pipeline.py) in the format of the large tier
(mc-validity common/code/mull/faithful_data.py, read by common/code/analysis.py):
  pairs.json, clean.json, elements.npz ({pid}_{a|b}_{line|branch|func|hits}), elements_meta.json,
  mutants_all.json, mutants/m<k>.json (status ok, kills, crashes, timedout, reached, line/file/elem), fu/ (follow-up
  inputs written by the generator; SIR source inputs are referenced by path, not copied).
Usage: sir_pack.py SRC_DIR OUT_DIR SUBJECT [MUTANT_SET_FILE]   (runs in the evalpy image: numpy)"""
import json, os, shutil, sys
import numpy as np

SRC, OUT, SUBJ = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(os.path.join(OUT, "mutants"), exist_ok=True)


def jl(p): return json.load(open(os.path.join(SRC, p)))


meta = jl("cov_meta.json")
meta = meta if isinstance(meta, list) else [meta]
names = [m["name"] for m in meta]
lines = [f"{n}:{ln}" for n, m in zip(names, meta) for ln in m["lines"]]
loff = np.cumsum([0] + [len(m["lines"]) for m in meta])
boff = np.cumsum([0] + [int(sum(m["nb"])) for m in meta])
foff = np.cumsum([0] + [len(m["flines"]) for m in meta])

P = jl("pairs.json")
cl = jl("clean.json")
IDX = {p["id"]: i for i, p in enumerate(P)}  # analysis.py needs integer pair ids; the generator id is kept as "name"
arrays, pairs_out = {}, []
for l in open(os.path.join(SRC, "cov.jsonl")):
    r = json.loads(l)
    pid = IDX[r["id"]]
    for side in "ab":
        d = r[side] if isinstance(r[side], list) else [r[side]]
        L, B, F, LC = [], [], [], []
        for i, c in enumerate(d):
            la = np.asarray(c["l"])
            L.append(np.nonzero(la > 0)[0] + loff[i])
            B.append(np.nonzero(np.asarray(c["b"]) > 0)[0] + boff[i])
            F.append(np.nonzero(np.asarray(c["f"]) > 0)[0] + foff[i])
            LC.append(la)
        li = np.concatenate(L).astype(np.int32)
        arrays[f"{pid}_{side}_line"] = li
        arrays[f"{pid}_{side}_branch"] = np.concatenate(B).astype(np.int32)
        arrays[f"{pid}_{side}_func"] = np.concatenate(F).astype(np.int32)
        lc = np.concatenate(LC)
        arrays[f"{pid}_{side}_hits"] = np.floor(np.log2(lc[li - 0])).astype(np.int8) if len(li) else np.zeros(0, np.int8)
covered = {int(k.split("_", 1)[0]) for k in arrays}
for p in P:
    if IDX[p["id"]] not in covered:
        continue
    rec = {"id": IDX[p["id"]], "name": p["id"]}
    rec.update({k: p[k] for k in ("mr", "src_test", "a", "b") if k in p})
    rec["rel"] = p.get("rel", "eq")
    rec["info"] = p.get("info", {})
    pairs_out.append(rec)
np.savez_compressed(os.path.join(OUT, "elements.npz"), **arrays)
mrs = sorted({p["mr"] for p in pairs_out})
# "suite": the large tier has the artifact's 10 sampled suites of 100 pairs per MR (analysis.py design_original uses
# suites 1..10). Here: per MR, a seeded shuffle of the clean pairs cut into 10 suites of min(100, n_clean // 10) pairs;
# every other pair gets suite 0 (still used by the random designs).
import random
for p in pairs_out:
    p["suite"] = 0
for mr in mrs:
    ps = [p for p in pairs_out if p["mr"] == mr and cl[p["name"]]["status"] == "pass"]
    random.Random(f"suite:{SUBJ}:{mr}").shuffle(ps)
    size = min(100, len(ps) // 10)
    for j, p in enumerate(ps[:10 * size]):
        p["suite"] = 1 + j // size
json.dump({"n_line": len(lines), "n_branch": int(boff[-1]), "n_func": int(foff[-1]), "lines": lines,
           "section": [x.rsplit(":", 1)[0] for x in lines], "mrs": mrs, "kinds": ["line", "branch", "func"]},
          open(os.path.join(OUT, "elements_meta.json"), "w"))
json.dump(pairs_out, open(os.path.join(OUT, "pairs.json"), "w"))
json.dump({str(p["id"]): {"status": cl[p["name"]]["status"]} for p in pairs_out}, open(os.path.join(OUT, "clean.json"), "w"))

M = jl("mutants_all.json")
if os.path.exists(os.path.join(SRC, "sample.json")):  # grep: only mutants on lines the pairs cover were run
    keep = set(jl("sample.json")["sample"])
    M = [m for m in M if m["k"] in keep]
    shutil.copy(os.path.join(SRC, "sample.json"), os.path.join(OUT, "sample.json"))
dflt = set()
if len(sys.argv) > 4 and os.path.exists(sys.argv[4]):
    dflt = {m["id"] for m in json.load(open(sys.argv[4]))}
nk = 0
recs = []
for m in M:
    r = json.load(open(os.path.join(SRC, "mutants", f"{m['k']}.json")))
    rec = {"mid": m["k"], "id": m["id"], "op": m["op"], "file": m["file"], "line": m["line"],
           "elem": f"{m['file']}:{m['line']}", "status": "ok", "kills": sorted(IDX[x] for x in r["killed"]),
           "crashes": sorted(IDX[x] for x in r["crashed"]), "timedout": sorted(IDX[x] for x in r["timedout"]),
           "reached": len(r["reached"])}
    if dflt:
        rec["cxx_default"] = m["id"] in dflt
    json.dump(rec, open(os.path.join(OUT, "mutants", f"m{m['k']}.json"), "w"))
    nk += bool(r["killed"])
    recs.append(rec)
json.dump(recs, open(os.path.join(OUT, "mutants_all.json"), "w"))
if os.path.isdir(os.path.join(SRC, "fu")):
    shutil.copytree(os.path.join(SRC, "fu"), os.path.join(OUT, "fu"), dirs_exist_ok=True)
json.dump({"subject": SUBJ, "tier": "small", "source": "SIR Siemens suite v2.0 (public mirror github.com/xuexuehan/Siemens-suite, checksums in notes)",
           "mrs": "Xie, Wong, Chen, Xu, IST 55(5) 2013, Sec. 4.1.3", "toolchain": "dc_sqlite image: gcc 11.4 + gcovr 6.0; clang-15 + Mull 0.34 (cxx_all)",
           "pairs": len(pairs_out), "clean_pass": sum(1 for p in pairs_out if cl[p["name"]]["status"] == "pass"),
           "mutants": len(M), "killed": nk}, open(os.path.join(OUT, "subject_meta.json"), "w"), indent=1)
print(SUBJ, "pairs", len(pairs_out), "lines", len(lines), "mutants", len(M), "killed", nk)
