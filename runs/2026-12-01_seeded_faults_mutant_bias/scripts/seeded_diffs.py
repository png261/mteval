#!/usr/bin/env python3
"""What the SIR seeded (hand-written) faults change, and whether a Mull cxx_all mutant can make the same change.

Usage: seeded_diffs.py OUT_DIR NAME=SIR_PROGRAM_DIR [NAME=SIR_PROGRAM_DIR ...]
  SIR_PROGRAM_DIR holds source.alt/source.orig and versions.alt/versions.orig/v<N> (SIR layout, as mirrored for the
  MTEval builds). Every .c/.h file of a version is compared with the original (diff -U0, whitespace changes ignored).
Each changed hunk gets an automatic first label (single-token change of a relational / arithmetic / logical operator,
of a constant or of an identifier; token insertion or deletion; added or deleted lines; other) and a flag telling
whether one Mull cxx_all operator produces exactly that change (Mull docs, "Supported Mutation Operators": relational
==/!=, <->=, >-<=, <=->, >=-<; boundary <=-<, <-<=, >=->, >->=; arithmetic +/-, -/+, */, /*, %/; -x->x; ++/--;
constant in an assignment or initialisation with its lowest bit flipped; removal of a call to a void function).
The labels are a first pass: the report uses them after reading every diff.
Outputs: OUT_DIR/seeded_diffs.json and seeded_diffs.txt (every diff, for reading)."""
import difflib
import json
import os
import re
import sys

TOK = re.compile(r"0[xX][0-9a-fA-F]+|\d+\.\d*(?:[eE][-+]?\d+)?|\d+|[A-Za-z_]\w*|\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|"
                 r"<<=|>>=|->|\+\+|--|&&|\|\||<=|>=|==|!=|\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<|>>|\S")
REL = {"<", "<=", ">", ">=", "==", "!="}
ARITH = {"+", "-", "*", "/", "%"}
LOGIC = {"&&", "||"}
MULL_PAIRS = {("==", "!="), ("!=", "=="), ("<", ">="), (">", "<="), ("<=", ">"), (">=", "<"), ("<=", "<"),
              ("<", "<="), (">=", ">"), (">", ">="), ("+", "-"), ("-", "+"), ("*", "/"), ("/", "*"), ("%", "/"),
              ("++", "--"), ("--", "++"), ("+=", "-="), ("-=", "+="), ("*=", "/="), ("/=", "*="), ("%=", "/="),
              ("&", "|"), ("|", "&"), ("^", "|"), ("<<", ">>"), (">>", "<<")}


def is_num(t):
    return bool(re.fullmatch(r"0[xX][0-9a-fA-F]+|\d+(\.\d*)?([eE][-+]?\d+)?", t))


def is_id(t):
    return bool(re.fullmatch(r"[A-Za-z_]\w*", t))


def num_val(t):
    try:
        return int(t, 0)
    except ValueError:
        return float(t)


COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.S)


def code_only(lines):
    """The hunk's code without comments (the seeders often wrote the fault kind in a comment)."""
    return COMMENT.sub(" ", "\n".join(lines))


def note_of(lines):
    m = [x.strip(" /*").strip() for x in re.findall(r"/\*(.*?)\*/", "\n".join(lines), re.S)]
    return "; ".join(x for x in m if x and "Last-Edit" not in x)


def label(old, new):
    """old/new: lists of source lines of one hunk -> (label, mull_exact, detail)."""
    old_c, new_c = code_only(old), code_only(new)
    o = TOK.findall(old_c)
    n = TOK.findall(new_c)
    if o == n:
        return "comment_or_layout", False, "no code change"
    old = [x for x in old_c.split("\n") if x.strip()]
    new = [x for x in new_c.split("\n") if x.strip()]
    if not old and new:
        return "added_code", False, f"{len(new)} line(s) added"
    if old and not new:
        joined = " ".join(old).strip()
        void_call = bool(re.fullmatch(r"[A-Za-z_]\w*\s*\(.*\)\s*;", joined))
        return "deleted_code", void_call, f"{len(old)} line(s) deleted" + (" (a call statement)" if void_call else "")
    sm = difflib.SequenceMatcher(a=o, b=n, autojunk=False)
    ops = [x for x in sm.get_opcodes() if x[0] != "equal"]
    if len(ops) == 1:
        tag, i1, i2, j1, j2 = ops[0]
        a, b = o[i1:i2], n[j1:j2]
        if tag == "replace" and len(a) == 1 and len(b) == 1:
            x, y = a[0], b[0]
            if x in REL and y in REL:
                return "relational_operator", (x, y) in MULL_PAIRS, f"{x} -> {y}"
            if x in ARITH and y in ARITH:
                return "arithmetic_operator", (x, y) in MULL_PAIRS, f"{x} -> {y}"
            if x in LOGIC and y in LOGIC:
                return "logical_operator", False, f"{x} -> {y}"
            if is_num(x) and is_num(y):
                exact = False
                try:
                    vx, vy = num_val(x), num_val(y)
                    exact = isinstance(vx, int) and isinstance(vy, int) and (vx ^ 1) == vy
                except ValueError:
                    pass
                return "constant", exact, f"{x} -> {y}"
            if is_id(x) and is_id(y):
                return "identifier", False, f"{x} -> {y}"
            if (x, y) in MULL_PAIRS:
                return "operator_other", True, f"{x} -> {y}"
            return "token_other", False, f"{x} -> {y}"
        # "600" -> "600+100": a changed constant written as an expression
        if tag == "insert" and len(b) == 2 and b[0] in ARITH and is_num(b[1]) and i1 > 0 and is_num(o[i1 - 1]):
            return "constant", False, f"{o[i1 - 1]} -> {o[i1 - 1]}{b[0]}{b[1]}"
        if tag == "delete":
            seg = " ".join(a)
            kind = "deleted_condition" if any(t in LOGIC for t in a) else "deleted_tokens"
            # only a removed unary minus is a Mull cxx_all change (cxx_minus_to_noop); '!' removal is not in cxx_all
            return kind, a == ["-"], f"deleted: {seg}"
        if tag == "insert":
            seg = " ".join(b)
            kind = "added_condition" if any(t in LOGIC for t in b) else "added_tokens"
            return kind, False, f"inserted: {seg}"
        return "replace_multi", False, f"{' '.join(a)} -> {' '.join(b)}"
    return "multi_change", False, f"{len(ops)} token changes"


def hunks(a_lines, b_lines):
    sm = difflib.SequenceMatcher(a=[x.strip() for x in a_lines], b=[x.strip() for x in b_lines], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            yield i1 + 1, [x.rstrip("\n") for x in a_lines[i1:i2]], [x.rstrip("\n") for x in b_lines[j1:j2]]


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res, txt = {}, []
    for arg in sys.argv[2:]:
        name, d = arg.split("=", 1)
        src = os.path.join(d, "source.alt", "source.orig")
        vdir = os.path.join(d, "versions.alt", "versions.orig")
        vers = sorted((v for v in os.listdir(vdir) if re.fullmatch(r"v\d+", v)), key=lambda v: int(v[1:]))
        res[name] = {}
        for v in vers:
            entries = []
            for f in sorted(os.listdir(os.path.join(vdir, v))):
                if not f.endswith((".c", ".h")):
                    continue
                po, pn = os.path.join(src, f), os.path.join(vdir, v, f)
                if not os.path.exists(po):
                    entries.append({"file": f, "line": None, "old": [], "new": ["<new file>"], "label": "new_file",
                                    "mull_exact": False, "detail": ""})
                    continue
                a = open(po, encoding="latin-1").readlines()
                b = open(pn, encoding="latin-1").readlines()
                for line, old, new in hunks(a, b):
                    lab, exact, detail = label(old, new)
                    if lab == "comment_or_layout":
                        continue
                    entries.append({"file": f, "line": line, "old": old, "new": new, "label": lab,
                                    "mull_exact": exact, "detail": detail, "seeder_note": note_of(new)})
            res[name][v] = entries
            txt.append(f"=== {name} {v}: {len(entries)} code hunk(s)")
            for e in entries:
                note = f"  // seeder: {e['seeder_note']}" if e["seeder_note"] else ""
                txt.append(f"  [{e['label']}{' | MULL' if e['mull_exact'] else ''}] {e['file']}:{e['line']}  {e['detail']}{note}")
                txt += [f"    - {x.strip()}" for x in e["old"]] + [f"    + {x.strip()}" for x in e["new"]]
    with open(os.path.join(out, "seeded_diffs.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    with open(os.path.join(out, "seeded_diffs.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(txt) + "\n")
    for name, vs in res.items():
        labs = {}
        for v, es in vs.items():
            key = es[0]["label"] if len(es) == 1 else ("multi_hunk" if es else "no_change")
            labs[key] = labs.get(key, 0) + 1
        print(name, len(vs), "versions", labs, flush=True)


if __name__ == "__main__":
    main()
