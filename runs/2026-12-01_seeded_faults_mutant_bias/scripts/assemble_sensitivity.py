#!/usr/bin/env python3
"""Collect the final ground-truth-sensitivity outputs, one run per subject, into results/sensitivity/.
tcas: first run (its package carries the cxx_default field). tot_info, replace, schedule, schedule2, print_tokens:
the re-run with cxx_default derived from operator names (the first run of these had no G5 and was stopped or
superseded). SQLite, DuckDB: the only run (all their mutants are cxx_default, so G5 = G1).
Usage: assemble_sensitivity.py RESULTS_DIR"""
import csv
import os
import shutil
import sys

R = sys.argv[1]
PICK = {"tcas": "sens_sir1", "totinfo": "sens_sir3", "replace": "sens_sir3", "schedule": "sens_sir4",
        "schedule2": "sens_sir4", "printtokens": "sens_sir5", "sqlite": "sens_dbms", "duckdb": "sens_dbms"}
out = os.path.join(R, "sensitivity")
if os.path.isdir(out):
    shutil.rmtree(out)
os.makedirs(out)
rows, head = [], None
for s, d in PICK.items():
    for f in (f"sens_{s}.json", f"scores_{s}.npz"):
        shutil.copy2(os.path.join(R, d, f), os.path.join(out, f))
    with open(os.path.join(R, d, "sensitivity_long.csv"), encoding="utf-8") as fh:
        rd = csv.reader(fh)
        h = next(rd)
        head = head or h
        assert h == head, "csv header differs between runs"
        rows += [r for r in rd if r[0] == s]
with open(os.path.join(out, "sensitivity_long.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(head)
    w.writerows(rows)
with open(os.path.join(out, "SOURCE.txt"), "w", encoding="utf-8") as fh:
    fh.write("subject -> run folder (results/<run>)\n" + "".join(f"{s} -> {d}\n" for s, d in PICK.items()))
print("assembled", len(PICK), "subjects,", len(rows), "rows")
