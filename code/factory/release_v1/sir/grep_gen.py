#!/usr/bin/env python3
"""Metamorphic pairs for SIR grep (v5 = GNU grep 2.4.2), medium tier.
MRs (all with output relation O_f == O_s, run with LC_ALL=C, extended regular expressions -E):
  xie_mr1  completely decompose a bracket: [a-c] -> (a|b|c)                   Xie et al. IST 2013, Sec. 4.1.1 MR1
  xie_mr2  split a bracket into two: [abcdef] -> ([ab]|[c-f])                 Xie et al. MR2
  xie_mr3  bracket simple characters: abc -> [a][b][c]                        Xie et al. MR3
  cao_mr1  range -> enumeration: [0-9] -> [0123456789]                        Cao et al. QSIC 2013, grep MR1
  cao_mr3  range <-> predefined class: [0-9] -> [[:digit:]]                   Cao et al. MR3
  cao_mr6  predefined class -> enumeration: [[:digit:]] -> [0123456789]       Cao et al. MR6
  (Cao MR2/5/8 put "\\|" inside brackets, which is not an equivalence in grep's syntax; MR4/7/9/10 need a 3-run
   pipeline. Both groups are left out and documented.)
Source tests follow Cao's design: regular expressions x input files. Regexes = the patterns of the SIR universe plus
seeded random ones built from bracket ranges/enumerations/classes and words of the input files; input files = the SIR
grep inputs plus SIR program sources (Cao used 10 files: grep inputs and sources of other SIR programs).
Args reference input files as "@F/<name>" (copied into OUT/files/). Usage: grep_gen.py GREP_DIR SIR_X OUT EXE [N_PER_MR] [SEED]"""
import json, os, random, re, shlex, shutil, subprocess, sys
from pathlib import Path

G, SX, OUT, EXE = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
N = int(sys.argv[5]) if len(sys.argv) > 5 else 500
SEED = int(sys.argv[6]) if len(sys.argv) > 6 else 20261124
rng = random.Random(SEED)
FD = OUT / "files"; FD.mkdir(parents=True, exist_ok=True)

# ---- input files (10, as in Cao): 2 SIR grep inputs + 8 SIR program sources
files = {"grep0.dat": G / "inputs/grep0.dat", "grep1.dat": G / "inputs/grep1.dat"}
for prog, f in [("tcas", "tcas.c"), ("schedule", "schedule.c"), ("schedule2", "schedule2.c"), ("replace", "replace.c"),
                ("totinfo", "tot_info.c"), ("printtokens", "print_tokens.c"), ("printtokens2", "print_tokens2.c")]:
    files[f] = SX / prog / "source.alt/source.orig" / f
files["grep.c"] = G / "versions.alt/versions.seeded/v5/grep.c"
for k, p in files.items():
    shutil.copy(p, FD / k)
FILES = sorted(files)
words = sorted({w for k in FILES for w in re.findall(rb"[A-Za-z]{2,6}", (FD / k).read_bytes())[:3000]})

# ---- ERE bracket tokenizer
CLASSES = {"digit": "0123456789", "lower": "abcdefghijklmnopqrstuvwxyz", "upper": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
           "xdigit": "0123456789ABCDEFabcdef"}
CLASSES["alpha"] = CLASSES["upper"] + CLASSES["lower"]
CLASSES["alnum"] = CLASSES["digit"] + CLASSES["alpha"]
META = set(".[]()*+?{}|^$\\")


def tokens(p):  # -> list of (kind, raw, members|None); kinds: br (bracket), esc, lit, meta
    out, i = [], 0
    while i < len(p):
        c = p[i]
        if c == "\\" and i + 1 < len(p):
            out.append(("esc", p[i:i + 2], None)); i += 2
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
            out.append(("br", p[i:j + 1], None)); i = j + 1
        elif c in META:
            out.append(("meta", c, None)); i += 1
        else:
            out.append(("lit", c, None)); i += 1
    return out


def br_parse(raw):  # bracket -> (neg, items) items: ("r",a,b) | ("c",name) | ("m",ch); None if unsupported
    body = raw[1:-1]; neg = body.startswith("^")
    if neg: body = body[1:]
    items, i = [], 0
    while i < len(body):
        if body.startswith("[:", i):
            k = body.find(":]", i + 2); items.append(("c", body[i + 2:k])); i = k + 2
        elif body.startswith(("[.", "[="), i):
            return None
        elif i + 2 < len(body) and body[i + 1] == "-" and body[i + 2] != "]":
            items.append(("r", body[i], body[i + 2])); i += 3
        else:
            items.append(("m", body[i])); i += 1
    return neg, items


def members(items):
    s = ""
    for it in items:
        if it[0] == "r":
            a, b = it[1], it[2]
            if not (a.isalnum() and b.isalnum() and a <= b and a.isdigit() == b.isdigit() and a.isupper() == b.isupper()):
                return None
            s += "".join(chr(x) for x in range(ord(a), ord(b) + 1))
        elif it[0] == "c":
            if it[1] not in CLASSES: return None
            s += CLASSES[it[1]]
        else:
            s += it[1]
    out = "".join(dict.fromkeys(s))
    return out if out and "]" not in out and "^" not in out[:1] and "-" not in out else None


def enum_br(ms, neg=False):
    return "[" + ("^" if neg else "") + ms + "]"


def esc(ch): return "\\" + ch if ch in META else ch


def pick(cands):
    if not cands: return None
    k, new = rng.choice(cands); return k, new


def rewrite(p, mr):
    t = tokens(p)
    if t is None: return None
    cands = []
    for k, (kind, raw, _) in enumerate(t):
        if mr == "xie_mr3":
            if kind == "lit" and raw.isalnum():
                cands.append((k, f"[{raw}]"))
            continue
        if kind != "br": continue
        pr = br_parse(raw)
        if pr is None: continue
        neg, items = pr
        ms = members(items)
        if mr == "xie_mr1" and not neg and ms and len(ms) <= 30 and (len(items) > 1 or items[0][0] != "m"):
            cands.append((k, "(" + "|".join(esc(c) for c in ms) + ")"))
        elif mr == "xie_mr2" and not neg and ms and len(ms) >= 2:
            cut = rng.randint(1, len(ms) - 1)
            cands.append((k, f"({enum_br(ms[:cut])}|{enum_br(ms[cut:])})"))
        elif mr == "cao_mr1" and any(it[0] == "r" for it in items) and all(it[0] != "c" for it in items) and ms:
            cands.append((k, enum_br(ms, neg)))
        elif mr == "cao_mr3":
            m = {("r", "0", "9"): "digit", ("r", "a", "z"): "lower", ("r", "A", "Z"): "upper"}
            if len(items) == 1 and tuple(items[0]) in m:
                cands.append((k, enum_br(f"[:{m[tuple(items[0])]}:]", neg)))
        elif mr == "cao_mr6" and any(it[0] == "c" for it in items) and all(it[0] != "c" or it[1] in CLASSES for it in items) and ms:
            cands.append((k, enum_br(ms, neg)))
    if mr == "xie_mr3":
        if not cands: return None
        t2 = list(t)
        for k, new in cands: t2[k] = ("lit", new, None)
        return "".join(x[1] for x in t2)
    c = pick(cands)
    if c is None: return None
    t2 = list(t); t2[c[0]] = ("br", c[1], None)
    return "".join(x[1] for x in t2)


# ---- source regexes: SIR universe patterns (-E compatible) + seeded random bracket regexes
uni = [l.strip() for l in open(G / "testplans.alt/v5/v0_1.tsl.universe.v0_2.tsl.universe.v0.cov.universe", encoding="latin-1") if l.strip()]
pats = []
for l in uni:
    m = re.fullmatch(r"-P\s*\[(.*)\]", l)
    try:
        a = shlex.split(m.group(1).replace("\\]", "]")) if m else []
    except ValueError:
        continue
    for x in a:
        if not x.startswith("-") and not x.startswith("../") and "[" in x:
            pats.append(x); break


def rnd_regex():
    parts = []
    for _ in range(rng.randint(1, 4)):
        r = rng.random()
        if r < 0.2: parts.append(rng.choice(["[0-9]", "[a-z]", "[A-Z]", "[a-f]", "[A-F0-9]", "[0-5]", "[g-m]"]))
        elif r < 0.35: parts.append(rng.choice(["[[:digit:]]", "[[:lower:]]", "[[:upper:]]", "[[:alpha:]]", "[[:alnum:]]", "[[:xdigit:]]"]))
        elif r < 0.5: parts.append("[" + "".join(rng.sample("abcdefghijklmnopqrstuvwxyz0123456789", rng.randint(2, 6))) + "]")
        elif r < 0.6: parts.append("[^" + "".join(rng.sample("aeiou0123", rng.randint(1, 4))) + "]")
        else: parts.append(rng.choice(words).decode("latin-1"))
        if rng.random() < 0.25: parts[-1] += rng.choice(["*", "+", "?"])
    s = "".join(parts)
    if rng.random() < 0.15: s = "^" + s
    if rng.random() < 0.1: s += "$"
    return s if "[" in s else "[a-z]" + s


regexes = list(dict.fromkeys(pats))
while len(regexes) < 1000:
    regexes.append(rnd_regex())
FLAGS = [[], ["-n"], ["-c"], ["-i"], ["-v"], ["-w"], ["-x"], ["-h"]]

def run(args):
    try:
        r = subprocess.run([EXE, *[a.replace("@F/", str(FD) + "/") for a in args]], capture_output=True, timeout=10,
                           env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"})
        return r.stdout.decode("latin-1")  # same as sir_pipeline.py: the relation compares stdout
    except subprocess.TimeoutExpired:
        return None

MRS = ["xie_mr1", "xie_mr2", "xie_mr3", "cao_mr1", "cao_mr3", "cao_mr6"]
stats = {m: {"eligible_sources": 0, "sampled": 0, "violated_on_orig": 0} for m in MRS}
pairs = []
for mr in MRS:
    cand = []
    for ri, rx in enumerate(regexes):
        new = rewrite(rx, mr)
        if new is None or new == rx: continue
        for f in FILES:
            cand.append((ri, rx, new, f))
    stats[mr]["eligible_sources"] = len(cand)
    rng.shuffle(cand)
    for ri, rx, new, f in cand[:N]:
        fl = rng.choice(FLAGS)
        a = ["-E", *fl, "-e", rx, f"@F/{f}"]
        b = ["-E", *fl, "-e", new, f"@F/{f}"]
        oa, ob = run(a), run(b)
        holds = oa is not None and oa == ob
        stats[mr]["sampled"] += 1; stats[mr]["violated_on_orig"] += (not holds)
        pairs.append({"id": f"{mr}_r{ri}_{f}", "mr": mr, "rel": "eq", "info": {}, "src_test": ri,
                      "a": {"args": a, "stdin": None}, "b": {"args": b, "stdin": None}, "holds_on_orig": holds})
json.dump(pairs, open(OUT / "pairs.json", "w"))
json.dump({"regexes": regexes, "files": FILES, "stats": stats}, open(OUT / "gen_stats.json", "w"), indent=1)
print(json.dumps(stats), "regexes", len(regexes), "from_universe", len(dict.fromkeys(pats)))
