#!/usr/bin/env python3
"""Cross-check with Nhóm 2's report of 29/11 (docs/MTEval_BaoCao_Q1_Q3.docx on branch meta_metric, table 9 and its
D_info sentence): with the same setup (k = 25, seed 0, the first 100 suites drawn from the valid pairs; this
analysis draws its 500 cross-MR suites with the same generator, so its first 100 suites are theirs), Kendall tau of
D_info and D_exec against MS_mt must come out as in their report. Usage: crosscheck_nhom2.py OUT.json NAME=SCORES.npz ..."""
import json
import sys

import numpy as np
from scipy import stats

# values printed in the report (3 decimals in table 9, 2 decimals in the D_info sentence for the other subjects)
REPORTED = {"replace": {"D_info": 0.246, "D_exec": -0.031}, "totinfo": {"D_info": 0.222, "D_exec": 0.296},
            "tcas": {"D_info": 0.25}, "sqlite": {"D_info": 0.28}, "duckdb": {"D_info": 0.33}}
out = {}
for arg in sys.argv[2:]:
    name, fn = arg.split("=", 1)
    z = np.load(fn)
    gt = z["cross|G1_MS_mt"][:100]
    out[name] = {}
    for met, rep in REPORTED.get(name, {}).items():
        t = float(stats.kendalltau(z[f"cross|{met}"][:100], gt).statistic)
        nd = 3 if abs(rep * 1000 - round(rep * 1000)) < 1e-9 and len(str(rep).split(".")[1]) == 3 else 2
        out[name][met] = {"ours_first_100": round(t, 4), "reported": rep, "match": round(t, nd) == rep}
        print(name, met, round(t, 4), "reported", rep, "match" if round(t, nd) == rep else "DIFFERENT", flush=True)
json.dump(out, open(sys.argv[1], "w"), indent=1)
