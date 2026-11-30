#!/usr/bin/env python3
"""Hand labels of the 122 SIR seeded faults of the six packaged programs, made on 01/12/2026 after reading every diff
in results/seeded/seeded_diffs.txt (diff of each versions.orig/v<N> against source.orig, comments removed), and the
tables built from them together with the detection data of the packages (results/profile/difficulty_<prog>.csv).

Usage: seeded_labels.py RESULTS_DIR      -> RESULTS_DIR/seeded/seeded_labels.csv, seeded_tables.json

Kind of change (one per version):
  rel      relational operator changed (< <= > >= == !=)          logic    && / || changed (or && -> &)
  arith    arithmetic or compound-assignment operator (* -> -, += -> =, unary minus removed)
  const    constant value changed (literal, #define, table entry, array size)
  operand  variable / symbol / type replaced by another one       offby1   index or bound off by one (+1 / -1)
  cond-    a clause of a condition deleted (incl. a removed guard)  cond+   a clause added to a condition
  stmt-    statement(s) deleted                                    stmt+    statement(s) or case label added
  expr     other rewrite of an expression (call -> variable, ternary changed, swapped branches, moved +1, ...)
  multi    two or more separate code changes in one version
Can one Mull cxx_all mutant (Mull 0.34, first order) produce it?
  exact    yes, the same change (e.g. >= -> >; 400 -> 401 in an assignment = lowest bit flipped)
  combo    every part is a Mull mutant, but the version combines several (a higher-order mutant)
  effect   a Mull mutant has the same effect (a removed call, or a call clause replaced by 42 = true)
  family   same kind of change, other value or operator than Mull makes (500 -> 550; == -> <=)
  none     no Mull cxx_all operator of that kind (logical connectors, deleted/added conditions or statements, ...)"""
import csv
import json
import os
import sys
from collections import Counter, defaultdict

L = {  # program: {version: (kind, mull, short note)}
    "tcas": {
        "v1": ("rel", "exact", ">= -> >"), "v2": ("operand", "none", "NOZCROSS -> MINSEP"),
        "v3": ("logic", "none", "&& -> ||"), "v4": ("logic", "none", "&& -> ||"),
        "v5": ("cond-", "none", "&& (Cur_Vertical_Sep > MAXALTDIFF) removed"), "v6": ("rel", "exact", "< -> <="),
        "v7": ("const", "family", "500 -> 550 (assignment)"), "v8": ("const", "family", "740 -> 700 (assignment)"),
        "v9": ("rel", "exact", "> -> >="), "v10": ("multi", "combo", "< -> <= in two functions"),
        "v11": ("multi", "none", "< -> <= twice, exclusive-or condition and else-branch removed"),
        "v12": ("logic", "none", "&& -> ||"), "v13": ("const", "none", "#define OLEV 600 -> 700"),
        "v14": ("const", "none", "#define MAXALTDIFF 600 -> 650"),
        "v15": ("multi", "none", "#define MINSEP 300 -> 650 and a condition clause removed"),
        "v16": ("const", "exact", "400 -> 401 (assignment)"), "v17": ("const", "exact", "500 -> 501 (assignment)"),
        "v18": ("const", "family", "640 -> 690 (assignment)"), "v19": ("const", "family", "740 -> 760 (assignment)"),
        "v20": ("rel", "exact", "> -> >="), "v21": ("expr", "none", "call -> (Up_Separation + NOZCROSS)"),
        "v22": ("expr", "none", "call -> Up_Separation"), "v23": ("expr", "none", "call -> (Up_Separation + NOZCROSS)"),
        "v24": ("expr", "none", "call -> Up_Separation"), "v25": ("rel", "exact", ">= -> >"),
        "v26": ("cond-", "none", "&& (Own_Tracked_Alt_Rate <= OLEV) removed"),
        "v27": ("cond-", "none", "&& (Cur_Vertical_Sep > MAXALTDIFF) removed"),
        "v28": ("expr", "none", "ternary condition negated"), "v29": ("expr", "none", "ternary -> else branch"),
        "v30": ("expr", "none", "ternary -> then branch"), "v31": ("multi", "none", "two lines added, a clause removed"),
        "v32": ("multi", "none", "two lines added, a clause removed"),
        "v33": ("offby1", "none", "table indices 0..3 -> 1..4"), "v34": ("expr", "none", "parentheses of a condition moved"),
        "v35": ("expr", "none", "ternary branches swapped"), "v36": ("const", "family", "#define DOWNWARD_RA 2 -> 1"),
        "v37": ("operand", "none", "index Alt_Layer_Value -> 0"), "v38": ("const", "none", "array size 4 -> 3"),
        "v39": ("rel", "exact", ">= -> >"), "v40": ("multi", "none", "two condition clauses removed"),
        "v41": ("cond-", "effect", "Own_Above_Threat() && removed (Mull: call -> 42 = true)"),
    },
    "totinfo": {
        "v1": ("stmt-", "none", "goto ret1 removed"), "v2": ("expr", "none", "!= 1 -> == 0"),
        "v3": ("const", "none", "MAXTBL -> MAXTBL-10 in a comparison"), "v4": ("expr", "none", "factor EPS * removed"),
        "v5": ("arith", "none", "+= -> ="), "v6": ("const", "none", "#define MAXLINE 256 -> 56"),
        "v7": ("rel", "exact", "> -> >="), "v8": ("arith", "exact", "unary minus removed"),
        "v9": ("arith", "none", "+= -> ="), "v10": ("operand", "none", "double -> float"),
        "v11": ("arith", "none", "+= -> ="), "v12": ("const", "none", "2.50662827465 -> 2.50663"),
        "v13": ("rel", "exact", "> -> >="), "v14": ("rel", "exact", "> -> >="),
        "v15": ("const", "none", "EPS -> EPS-.000001"), "v16": ("const", "none", "0.0 -> 0.1 in a comparison"),
        "v17": ("arith", "family", "* -> -"), "v18": ("rel", "family", "<= -> == twice"),
        "v19": ("const", "none", "#define MAXLINE 256 -> 26"), "v20": ("cond-", "none", "|| cdf <= 0 removed"),
        "v21": ("const", "none", "#define MAXTBL 1000 -> 5000"), "v22": ("const", "none", "0.0 -> 1.0 in a comparison"),
        "v23": ("const", "exact", "n = 1 -> n = 0 (assignment)"),
    },
    "replace": {
        "v1": ("offby1", "none", "src[*i - 1] -> src[*i]"), "v2": ("stmt-", "none", "escape handling commented out"),
        "v3": ("cond-", "none", "&& (lastm != m) removed"), "v4": ("operand", "none", "lastm -> i"),
        "v5": ("rel", "exact", "<= -> <"), "v6": ("multi", "none", "> -> >= and i = offset -> break"),
        "v7": ("operand", "none", "EOL -> ANY"), "v8": ("cond-", "none", "|| c == CLOSURE removed"),
        "v9": ("cond-", "none", "&& (src[*i-1] <= src[*i+1]) removed"),
        "v10": ("cond-", "none", "&& isalnum(src[*i + 1]) removed"),
        "v11": ("expr", "none", "<= -> > and src[*i+1] -> src[*i]"), "v12": ("const", "none", "#define MAXPAT MAXSTR -> 50"),
        "v13": ("stmt+", "none", "if (m == -1) ... else i = i + 2 added"),
        "v14": ("cond-", "none", "&& (!locate(...)) removed"), "v15": ("offby1", "none", "result = i -> i + 1"),
        "v16": ("cond+", "none", "|| c == ANY added"), "v17": ("const", "family", "ESCAPE -> NEWLINE (assignment)"),
        "v18": ("cond-", "none", "(lin[*i] != NEWLINE) && removed"), "v19": ("multi", "none", "getline rewritten"),
        "v20": ("const", "family", "ESCAPE -> ENDSTR (assignment)"), "v21": ("multi", "none", "four changes"),
        "v22": ("expr", "none", "NEGATE test moved to arg[*i + 1], increment dropped"),
        "v23": ("offby1", "none", "s[*i + 1] -> s[*i]"), "v24": ("stmt-", "none", "guard if (lin[*i] == NEWLINE) removed"),
        "v25": ("rel", "family", "== -> <="), "v26": ("offby1", "none", "j+1 -> j"),
        "v27": ("cond-", "none", "c == EOL || removed"), "v28": ("cond+", "none", "|| c == CCL added"),
        "v29": ("cond+", "none", "|| c == NCCL added"), "v30": ("cond+", "none", "|| c != LITCHAR added"),
        "v31": ("rel", "family", "!= -> >="), "v32": ("logic", "none", "&& -> &"),
    },
    "schedule": {
        "v1": ("operand", "none", "f_ele -> f_list->first"), "v2": ("expr", "none", "where +1 is added moved"),
        "v3": ("const", "none", "+ 1 -> + 1.1"), "v4": ("offby1", "none", "count > 0 -> count > 1"),
        "v5": ("cond-", "none", "guard if (proc) removed"), "v6": ("operand", "none", "f_ele -> f_list"),
        "v7": ("stmt+", "none", "if (ratio == 1.0) n--; added twice"), "v8": ("stmt-", "none", "proc->priority = prio removed"),
        "v9": ("offby1", "none", "MAXPRIO+1 -> MAXPRIO"),
    },
    "schedule2": {
        "v1": ("stmt-", "none", "priority range check removed"), "v2": ("stmt-", "none", "index clamp removed"),
        "v3": ("stmt-", "none", "ratio range check removed"), "v4": ("stmt-", "none", "input-draining loop removed"),
        "v5": ("stmt+", "none", "if (prio < 1) return added"), "v6": ("const", "family", "initial values -1 -> 1"),
        "v7": ("rel", "exact", "> -> >="), "v8": ("stmt-", "none", "priority range check removed"),
        "v9": ("expr", "none", "reschedule(0) -> get_current()"), "v10": ("stmt-", "none", "status check removed"),
    },
    "printtokens": {
        "v1": ("multi", "none", "case 32 moved in two switches"), "v2": ("stmt+", "none", "case 12 label added"),
        "v3": ("stmt-", "effect", "unget_char call removed (Mull: call replaced)"),
        "v4": ("const", "none", "table entry 28 -> 27"), "v5": ("stmt-", "none", "token_ind= removed"),
        "v6": ("multi", "none", "six table entries changed"), "v7": ("const", "none", "80 -> 10 in a comparison"),
    },
}
KIND_ORDER = ["rel", "logic", "arith", "const", "operand", "offby1", "cond-", "cond+", "stmt-", "stmt+", "expr", "multi"]
MULL_ORDER = ["exact", "combo", "effect", "family", "none"]


def main():
    res = sys.argv[1]
    rows = []
    for prog, vs in L.items():
        det = {}
        with open(os.path.join(res, "profile", f"difficulty_{prog}.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["kind"] == "seeded":
                    det[r["id"]] = r
        assert set(det) == set(vs), f"{prog}: labels {sorted(set(vs) ^ set(det))} do not match the package"
        for v, (kind, mull, note) in sorted(vs.items(), key=lambda x: int(x[0][1:])):
            d = det[v]
            rows.append({"program": prog, "version": v, "kind": kind, "mull": mull, "note": note,
                         "detected": int(d["n_kill"]) > 0, "n_kill": int(d["n_kill"]), "p": float(d["p"]),
                         "q25": float(d["q25"])})
    with open(os.path.join(res, "seeded", "seeded_labels.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    t = {"n": len(rows), "kind": {}, "mull": {}, "by_program": {}, "kind_x_mull": {}}
    for k in KIND_ORDER:
        rs = [r for r in rows if r["kind"] == k]
        t["kind"][k] = {"n": len(rs), "detected": sum(r["detected"] for r in rs)}
    for m in MULL_ORDER:
        rs = [r for r in rows if r["mull"] == m]
        t["mull"][m] = {"n": len(rs), "detected": sum(r["detected"] for r in rs)}
    for prog in L:
        rs = [r for r in rows if r["program"] == prog]
        t["by_program"][prog] = {"n": len(rs), "detected": sum(r["detected"] for r in rs),
                                 "mull": dict(Counter(r["mull"] for r in rs)), "kind": dict(Counter(r["kind"] for r in rs))}
    kx = defaultdict(Counter)
    for r in rows:
        kx[r["kind"]][r["mull"]] += 1
    t["kind_x_mull"] = {k: dict(kx[k]) for k in KIND_ORDER}
    with open(os.path.join(res, "seeded", "seeded_tables.json"), "w", encoding="utf-8") as f:
        json.dump(t, f, indent=1)
    print(json.dumps({k: t[k] for k in ("n", "kind", "mull")}, indent=0))


if __name__ == "__main__":
    main()
