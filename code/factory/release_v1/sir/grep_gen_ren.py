#!/usr/bin/env python3
"""Supplementary metamorphic pairs for SIR grep (v5 = GNU grep 2.4.2): four MRs of Ren, Zheng, Liu, Chen, "Fine-grained
approach to metamorphic slicing", IST 200 (2026) 108297, as implemented in their artifact github.com/BUAA-SUT/EMS
(code/grep/MRs/MR.py, classes MR5, MR7, MR8, MR12). All four widen or narrow the set of strings the pattern matches, so
the set of selected lines can only grow or shrink: output relation "sub" (sir_rel.py).
  ren_mr5   literal pattern -> bracket of its characters (shuffled): abc -> [cba]       source lines in follow-up lines
  ren_mr7   shrink a range by its last character: [a-z] -> [a-y]                      follow-up lines in source lines
  ren_mr8   extend a range by one character: [a-y] -> [a-z]                            source lines in follow-up lines
  ren_mr12  replace a run of literal characters by as many dots: ab -> ..              source lines in follow-up lines
Differences from the artifact, all in the choice of source tests, not in the MRs:
  - source regexes and input files are those of grep_xie (gen_stats.json, files/), so both pair sets share the inputs;
    ren_mr5 needs a literal pattern, which that pool does not have: its sources are words of the input files (as Cao
    and Xie build random regexes from them);
  - ren_mr5 never runs with -x or -w (a line equal to the word is not a line equal to one character), ren_mr8 skips a
    new range end in "[]^-\\", ren_mr12 skips patterns with "{" (digits of a bound are not literals) and replaces one
    run of literals, where the artifact calls str.replace on the whole pattern (that can also hit brackets);
  - -v swaps the direction of the relation, -c compares the two counts.
The other eight MRs of the artifact are equal to MRs already in grep_xie (MR1-4), need the authors' special target files
(MR9, MR11), or are not equivalences under -x/-w (MR10 x -> x+); MR6 is MR5 with "|" instead of a bracket.
Usage: grep_gen_ren.py XIE_DIR OUT EXE [N_PER_MR] [SEED]   (EXE = the clean binary; holds_on_orig is recorded)"""
import json, random, re, shutil, subprocess, sys
from pathlib import Path

import sir_rel

XIE, OUT, EXE = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
N = int(sys.argv[4]) if len(sys.argv) > 4 else 500
SEED = int(sys.argv[5]) if len(sys.argv) > 5 else 20261130
rng = random.Random(SEED)
OUT.mkdir(parents=True, exist_ok=True)
if not (OUT / "files").exists():
    shutil.copytree(XIE / "files", OUT / "files")
FD = OUT / "files"
gs = json.load(open(XIE / "gen_stats.json"))
REGEXES, FILES = gs["regexes"], gs["files"]
META = set(".[]()*+?{}|^$\\")
FLAGS = [[], ["-n"], ["-c"], ["-i"], ["-v"], ["-w"], ["-x"], ["-h"]]  # as grep_gen.py
RANGE = re.compile(r"\[(\w)-(\w)\]")  # the artifact's get_range_charaters_MR1: r'\[\w-\w\]', first match


def tokens(p):  # as grep_gen.py: list of (kind, raw); kinds: br, esc, lit, meta; None if a bracket is not closed
    out, i = [], 0
    while i < len(p):
        c = p[i]
        if c == "\\" and i + 1 < len(p):
            out.append(("esc", p[i:i + 2])); i += 2
        elif c == "[":
            j = i + 1
            if j < len(p) and p[j] == "^": j += 1
            if j < len(p) and p[j] == "]": j += 1
            while j < len(p) and p[j] != "]":
                if p[j] == "[" and j + 1 < len(p) and p[j + 1] in ":.=":
                    k = p.find(p[j + 1] + "]", j + 2)
                    if k < 0: return None
                    j = k + 2
                else:
                    j += 1
            if j >= len(p): return None
            out.append(("br", p[i:j + 1])); i = j + 1
        elif c in META:
            out.append(("meta", c)); i += 1
        else:
            out.append(("lit", c)); i += 1
    return out


def range_tok(p):  # first bracket token that is exactly [x-y] with x <= y
    t = tokens(p)
    if t is None: return None
    for k, (kind, raw) in enumerate(t):
        m = RANGE.fullmatch(raw) if kind == "br" else None
        if m and m.group(1) <= m.group(2):
            return t, k, m.group(1), m.group(2)
    return None


def mr7(p):
    r = range_tok(p)
    if r is None: return None
    t, k, x, y = r
    if ord(y) - 1 < ord(x): return None
    t = list(t); t[k] = ("br", f"[{x}-{chr(ord(y) - 1)}]")
    return "".join(raw for _, raw in t)


def mr8(p):
    r = range_tok(p)
    if r is None: return None
    t, k, x, y = r
    z = chr(ord(y) + 1)
    if z in "[]^-\\": return None
    t = list(t); t[k] = ("br", f"[{x}-{z}]")
    return "".join(raw for _, raw in t)


def mr12(p):
    if "{" in p: return None
    t = tokens(p)
    if t is None: return None
    runs, k = [], 0
    while k < len(t):
        if t[k][0] == "lit" and t[k][1].isalnum():
            j = k
            while j < len(t) and t[j][0] == "lit" and t[j][1].isalnum(): j += 1
            runs.append((k, j)); k = j
        else:
            k += 1
    if not runs: return None
    a, b = rng.choice(runs)
    return "".join("." if a <= i < b else raw for i, (_, raw) in enumerate(t))


def mr5(w):
    cs = list(w); rng.shuffle(cs)
    return "[" + "".join(cs) + "]"


def run(args):
    try:
        r = subprocess.run([EXE, *[a.replace("@F/", str(FD) + "/") for a in args]], capture_output=True, timeout=10,
                           env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"})
        return r.stdout.decode("latin-1")
    except subprocess.TimeoutExpired:
        return None


words = sorted({w.decode() for f in FILES for w in re.findall(rb"[A-Za-z]{2,6}", (FD / f).read_bytes())[:3000]})
SRC = {"ren_mr5": [(i, w) for i, w in enumerate(words)], "ren_mr7": list(enumerate(REGEXES)),
       "ren_mr8": list(enumerate(REGEXES)), "ren_mr12": list(enumerate(REGEXES))}
FN = {"ren_mr5": mr5, "ren_mr7": mr7, "ren_mr8": mr8, "ren_mr12": mr12}
SUPER = {"ren_mr5": True, "ren_mr7": False, "ren_mr8": True, "ren_mr12": True}  # True: source lines in follow-up lines
stats = {m: {"eligible_sources": 0, "sampled": 0, "violated_on_orig": 0} for m in FN}
pairs = []
for mr in FN:
    cand = []
    for ri, rx in SRC[mr]:
        new = FN[mr](rx)
        if new is None or new == rx: continue
        for f in FILES:
            cand.append((ri, rx, new, f))
    stats[mr]["eligible_sources"] = len(cand)
    rng.shuffle(cand)
    flags = [fl for fl in FLAGS if not (mr == "ren_mr5" and fl in (["-w"], ["-x"]))]
    for ri, rx, new, f in cand[:N]:
        fl = rng.choice(flags)
        a = ["-E", *fl, "-e", rx, f"@F/{f}"]
        b = ["-E", *fl, "-e", new, f"@F/{f}"]
        info = {"d": "ab" if SUPER[mr] != ("-v" in fl) else "ba", "c": "-c" in fl}
        oa, ob = run(a), run(b)
        holds = sir_rel.check("sub", info, oa, ob)
        stats[mr]["sampled"] += 1; stats[mr]["violated_on_orig"] += (not holds)
        pairs.append({"id": f"{mr}_r{ri}_{f}", "mr": mr, "rel": "sub", "info": info, "src_test": ri,
                      "a": {"args": a, "stdin": None}, "b": {"args": b, "stdin": None}, "holds_on_orig": holds})
assert len({p["id"] for p in pairs}) == len(pairs), "duplicate pair id"
json.dump(pairs, open(OUT / "pairs.json", "w"))
json.dump({"regexes": REGEXES, "words": words, "files": FILES, "stats": stats, "seed": SEED}, open(OUT / "gen_stats.json", "w"), indent=1)
print(json.dumps(stats), "regexes", len(REGEXES), "words", len(words))
