#!/usr/bin/env python3
"""Metamorphic pairs for the SIR Siemens programs from the MRs of Xie, Wong, Chen, Xu, "Metamorphic slice", IST 55(5)
2013, Sec. 4.1.3 (three MRs per program). Source tests = the SIR universe. Free choices the paper leaves open (which
occurrence / table / lines, the factor k, ...) use a seeded RNG. A source test is ineligible for an MR when the paper's
construction does not apply (e.g. no comment to delete) or the result would exceed a documented program limit.
Sides: {"args": [...], "stdin": "inputs:<path in SIR inputs/>" | "fu:<file in OUT/fu/>" | null}.
Usage: sir_gen.py PROG UNIVERSE INPUTS_DIR ORIG_EXE OUT_DIR [SEED]"""
import json, os, random, re, shlex, subprocess, sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sir_rel

PROG, UNI, INP, EXE, OUT = sys.argv[1:6]
SEED = int(sys.argv[6]) if len(sys.argv) > 6 else 20261124
rng = random.Random(f"{SEED}:{PROG}")
OUT = Path(OUT); FU = OUT / "fu"; FU.mkdir(parents=True, exist_ok=True)


def parse_line(l):
    try:
        t = shlex.split(l)
    except ValueError:
        return None
    if "<" in t:
        i = t.index("<")
        if len(t) != i + 2:
            return None
        return t[:i], t[i + 1]
    return t, None


def run(args, stdin_path):
    try:
        f = open(stdin_path, "rb") if stdin_path else subprocess.DEVNULL
        r = subprocess.run([EXE, *args], stdin=f, capture_output=True, timeout=10, cwd=INP)
        return r.stdout.decode("latin-1")
    except (subprocess.TimeoutExpired, OSError):
        return None


# ---------------- schedule / schedule2 ----------------
def first(l):
    t = l.split()
    return t[0] if t else None


# Ratio of MR1/MR2. schedule: 0.999, not the paper's 1.00: SIR schedule picks n = (int)(count*r + 1), so 1.00 points past
# the queue end (no-op). schedule2 clamps the index, so it keeps the paper's 1.00 (as in the released package and README).
SCH_R = "0.999" if PROG == "schedule" else "1.00"


def sch_mr1(lines):  # QUANTUM_EXPIRE "5" == "3" + "4 1.00"
    idx = [i for i, l in enumerate(lines) if l.split() == ["5"]]
    if not idx:
        return None
    i = rng.choice(idx)
    return lines[:i] + ["3", f"4 {SCH_R}"] + lines[i + 1:]


def sch_mr2(lines):  # NEW_JOB "1 i+1" == "1 i" + "2 i 1.00"  (i = 1, 2)
    idx = [i for i, l in enumerate(lines) if len(l.split()) == 2 and l.split()[0] == "1" and l.split()[1] in ("2", "3")]
    if not idx:
        return None
    i = rng.choice(idx)
    p = int(lines[i].split()[1]) - 1
    return lines[:i] + [f"1 {p}", f"2 {p} {SCH_R}"] + lines[i + 1:]  # ratio: see SCH_R


def sch_mr3(lines):  # in a segment of commands 1..5, drop all 3/4 and append k = m - n "3"s or -k "4 r"s
    segs, cur = [], []
    for i, l in enumerate(lines):
        if first(l) in ("1", "2", "3", "4", "5"):
            cur.append(i)
        else:
            if cur:
                segs.append(cur)
            cur = []
    if cur:
        segs.append(cur)
    segs = [s for s in segs if any(first(lines[i]) in ("3", "4") for i in s)]
    if not segs:
        return None
    s = rng.choice(segs)
    m = sum(1 for i in s if first(lines[i]) == "3")
    n = sum(1 for i in s if first(lines[i]) == "4")
    k = m - n
    keep = [lines[i] for i in s if first(lines[i]) not in ("3", "4")]
    ins = ["3"] * k if k > 0 else [f"4 {rng.random():.2f}" for _ in range(-k)]
    return lines[:s[0]] + keep + ins + lines[s[-1] + 1:]


# ---------------- print_tokens / print_tokens2 ----------------
def pt_mr1(b):  # lower case -> upper case
    nb = bytes(c - 32 if 97 <= c <= 122 else c for c in b)
    return nb if nb != b else None


def pt_mr2(b):  # delete comments (';' to end of line, outside strings)
    out = []
    for line in b.split(b"\n"):
        ins, cut = False, None
        for j, c in enumerate(line):
            if c == 34:
                ins = not ins
            elif c == 59 and not ins:
                cut = j
                break
        out.append(line if cut is None else line[:cut])
    nb = b"\n".join(out)
    return nb if nb != b else None


def pt_mr3(b):  # insert ';' at the beginning of arbitrarily chosen lines
    lines = b.split(b"\n")
    cand = [i for i, l in enumerate(lines) if l.strip()]
    if not cand:
        return None
    pick = set(rng.sample(cand, max(1, round(0.3 * len(cand)))))
    return b"\n".join(b";" + l if i in pick else l for i, l in enumerate(lines))


# ---------------- tot_info ----------------
INT = re.compile(r"-?\d+")


def ti_parse(text):  # -> (lines, tables); tables: {r, c, vals, lines, hdr}; None if not cleanly parsable
    lines = text.split("\n")
    tabs, need, cur = [], None, None
    for i, l in enumerate(lines):
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        toks = s.split()
        if need is None:
            if len(toks) != 2 or not all(INT.fullmatch(x) for x in toks):
                return None
            r, c = map(int, toks)
            cur = {"r": r, "c": c, "vals": [], "lines": [i], "hdr": i}
            tabs.append(cur)
            need = r * c if r * c > 0 else None
            continue
        if not all(INT.fullmatch(x) for x in toks) or len(toks) > need:
            return None
        cur["vals"] += [int(x) for x in toks]
        cur["lines"].append(i)
        need -= len(toks)
        if need == 0:
            need = None
    if need:
        return None
    return lines, tabs


def ti_rewrite(lines, t, r, c, vals):
    out = []
    for i, l in enumerate(lines):
        if i == t["hdr"]:
            out.append(f"{r} {c}")
            out += [" ".join(str(v) for v in vals[k * c:(k + 1) * c]) for k in range(r)]
        elif i in t["lines"]:
            continue
        else:
            out.append(l)
    return "\n".join(out)


def ti_valid_tables(o_s, tabs):
    res = sir_rel._ti_tables(o_s)
    if len(res) != len(tabs):
        return []
    return [k for k, x in enumerate(res) if sir_rel.TOT.search(x)]


# ---------------- replace (pattern language of SIR replace.c) ----------------
RESERVED = set("%$?[]*@^!-")


def rp_parse(p):  # -> list of (kind, raw); None if malformed
    el, i, n = [], 0, len(p)
    while i < n:
        c = p[i]
        if c == "%" and i == 0:
            el.append(("bol", c)); i += 1
        elif c == "$" and i == n - 1:
            el.append(("eol", c)); i += 1
        elif c == "?":
            el.append(("any", c)); i += 1
        elif c == "*" and el and el[-1][0] not in ("bol", "eol", "star"):
            el.append(("star", c)); i += 1
        elif c == "[":
            j = i + 1
            while j < n and p[j] != "]":
                j += 2 if p[j] == "@" else 1
            if j >= n:
                return None
            el.append(("ccl", p[i:j + 1])); i = j + 1
        elif c == "@":
            if i + 1 >= n:
                return None
            el.append(("esc", p[i:i + 2])); i += 2
        else:
            el.append(("lit", c)); i += 1
    return el


def rp_join(el):
    return "".join(x[1] for x in el)


def rp_mr1(el):  # [a-f] -> [abcdef]; [abc] -> a permutation
    cand = []
    for k, (kind, raw) in enumerate(el):
        if kind != "ccl" or "@" in raw:
            continue
        body = raw[1:-1]
        neg = body.startswith("^")
        body = body[1:] if neg else body
        if not body:
            continue
        if "-" in body[1:-1]:
            out, j, ok = "", 0, True
            while j < len(body):
                if j + 2 < len(body) and body[j + 1] == "-":
                    a, b = body[j], body[j + 2]
                    if not (a.isalnum() and b.isalnum() and a <= b and a.isdigit() == b.isdigit() and a.isupper() == b.isupper()):
                        ok = False
                        break
                    out += "".join(chr(x) for x in range(ord(a), ord(b) + 1))
                    j += 3
                else:
                    out += body[j]
                    j += 1
            if ok and "-" not in out:
                cand.append((k, "[" + ("^" if neg else "") + out + "]"))
        elif "-" not in body and len(set(body)) >= 2:
            s = list(body)
            for _ in range(10):
                rng.shuffle(s)
                if "".join(s) != body:
                    break
            cand.append((k, "[" + ("^" if neg else "") + "".join(s) + "]"))
    if not cand:
        return None
    k, new = rng.choice(cand)
    el = list(el)
    el[k] = ("ccl", new)
    return rp_join(el)


def rp_mr2(el):  # bracket simple characters: a -> [a]
    out, hit = [], False
    for kind, raw in el:
        if kind == "lit" and raw not in RESERVED and raw.strip():
            out.append(("ccl", f"[{raw}]")); hit = True
        else:
            out.append((kind, raw))
    return rp_join(out) if hit else None


def rp_mr3(el):  # escaped reserved character -> bracketed: @$ -> [$]
    out, hit = [], False
    for kind, raw in el:
        if kind == "esc" and raw[1] in "%$?*[":
            out.append(("ccl", f"[{raw[1]}]")); hit = True
        else:
            out.append((kind, raw))
    return rp_join(out) if hit else None


MRS = {
    "schedule": [("xie_mr1", "eq"), ("xie_mr2", "eq"), ("xie_mr3", "count_eq")],
    "schedule2": [("xie_mr1", "count_eq"), ("xie_mr2", "count_eq"), ("xie_mr3", "count_eq")],
    "printtokens": [("xie_mr1", "pt_upper"), ("xie_mr2", "eq"), ("xie_mr3", "pt_subset")],
    "printtokens2": [("xie_mr1", "pt_upper"), ("xie_mr2", "eq"), ("xie_mr3", "pt_subset")],
    "totinfo": [("xie_mr1", "ti_total2"), ("xie_mr2", "ti_dup"), ("xie_mr3", "ti_scale")],
    "replace": [("xie_mr1", "eq"), ("xie_mr2", "eq"), ("xie_mr3", "eq")],
}[PROG]


def follow_up(mr, args, sin, data, o_s):
    """-> (fargs, fdata, info) or None (ineligible)."""
    if PROG in ("schedule", "schedule2"):
        if sin is None:
            return None
        new = {"xie_mr1": sch_mr1, "xie_mr2": sch_mr2, "xie_mr3": sch_mr3}[mr](data.decode("latin-1").split("\n"))
        return None if new is None else (args, "\n".join(new).encode("latin-1"), {})
    if PROG.startswith("printtokens"):
        if sin is None:
            return None
        nb = {"xie_mr1": pt_mr1, "xie_mr2": pt_mr2, "xie_mr3": pt_mr3}[mr](data)
        return None if nb is None else (args, nb, {})
    if PROG == "totinfo":
        if sin is None or o_s is None:
            return None
        text = data.decode("latin-1")
        if mr == "xie_mr1":
            if not sir_rel._ti_total(o_s):
                return None
            return args, (text + ("" if text.endswith("\n") else "\n") + text).encode("latin-1"), {}
        pr = ti_parse(text)
        ok = ti_valid_tables(o_s, pr[1]) if pr else []
        if not ok:
            return None
        lines, tabs = pr
        t = rng.choice(ok)
        T = tabs[t]
        if mr == "xie_mr2":
            if 2 * T["r"] * T["c"] > 1000:  # MAXTBL in tot_info.c
                return None
            return args, ti_rewrite(lines, T, 2 * T["r"], T["c"], T["vals"] + T["vals"]).encode("latin-1"), {"t": t, "r": T["r"], "c": T["c"]}
        k = rng.randint(2, 5)
        return args, ti_rewrite(lines, T, T["r"], T["c"], [k * v for v in T["vals"]]).encode("latin-1"), {"t": t, "k": k}
    if PROG == "replace":
        if not args:
            return None
        el = rp_parse(args[0])
        newp = None if el is None else {"xie_mr1": rp_mr1, "xie_mr2": rp_mr2, "xie_mr3": rp_mr3}[mr](el)
        if newp is None or len(newp) >= 100:  # MAXSTR in replace.c
            return None
        return [newp] + args[1:], data, {}
    raise ValueError(PROG)


pairs = []
stats = {m: {"eligible": 0, "ineligible": 0, "same_input": 0, "violated_on_orig": 0} for m, _ in MRS}
tests = [l.strip() for l in open(UNI, encoding="latin-1") if l.strip()]
for ti, line in enumerate(tests):
    tid = ti + 1
    pl = parse_line(line)
    sp = None
    if pl is not None and pl[1]:
        sp = os.path.join(INP, pl[1])
    if pl is None or (sp and not os.path.isfile(sp)):
        for st in stats.values():
            st["ineligible"] += 1
        continue
    args, sin = pl
    data = open(sp, "rb").read() if sp else b""
    o_s = run(args, sp)
    for mr, rel in MRS:
        st = stats[mr]
        fu = follow_up(mr, args, sin, data, o_s)
        if fu is None:
            st["ineligible"] += 1
            continue
        fargs, fdata, info = fu
        if fargs == args and fdata == data:
            st["same_input"] += 1
            continue
        pid = f"{mr}_t{tid}"
        if fdata == data and sin:
            fstdin, fpath = f"inputs:{sin}", sp
        else:
            (FU / pid).write_bytes(fdata)
            fstdin, fpath = f"fu:{pid}", str(FU / pid)
        o_f = run(fargs, fpath)
        holds = sir_rel.check(rel, info, o_s, o_f)
        st["eligible"] += 1
        st["violated_on_orig"] += (not holds)
        pairs.append({"id": pid, "mr": mr, "rel": rel, "info": info, "src_test": tid,
                      "a": {"args": args, "stdin": f"inputs:{sin}" if sin else None},
                      "b": {"args": fargs, "stdin": fstdin}, "holds_on_orig": holds})
json.dump(pairs, open(OUT / "pairs.json", "w"))
json.dump(stats, open(OUT / "gen_stats.json", "w"), indent=1)
print(PROG, json.dumps(stats), flush=True)
