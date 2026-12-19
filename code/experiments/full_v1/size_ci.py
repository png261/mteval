"""t CI over systems for the size effect (tau_raw - partial_tau_size), source results/meta/size_control.csv.

Writes results/meta_v3/size_ci.csv. Used by the paper (RQ2, "Not fixing size").
"""
import numpy as np
import pandas as pd
from scipy import stats

d = pd.read_csv("results/meta/size_control.csv")
rows = []
for m in ["C_branch", "C_line", "MC_line"]:
    x = d[d.metric == m]
    diff = (x.tau_raw - x.partial_tau_size).to_numpy()
    n = len(diff)
    h = stats.t.ppf(0.975, n - 1) * diff.std(ddof=1) / np.sqrt(n)
    rows.append({"metric": m, "n": n, "tau_raw": x.tau_raw.mean(), "partial": x.partial_tau_size.mean(),
                 "change": diff.mean(), "lo": diff.mean() - h, "hi": diff.mean() + h, "positive": int((diff > 0).sum())})
pd.DataFrame(rows).round(4).to_csv("results/meta_v3/size_ci.csv", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
