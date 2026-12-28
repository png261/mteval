"""Size of the differences between z3_scores_96 and the server copy of the Z3 files. Read-only.

    python -I z3diff.py <drive folder> <out csv>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DRIVE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
acc = {}
for p in sorted((DRIVE / "z3_scores_96" / "z3").glob("*.csv.gz")):
    a, b = pd.read_csv(p), pd.read_csv(DRIVE / "scores" / "z3" / p.name)
    assert (a.suite_id == b.suite_id).all() and (a.mrs == b.mrs).all()
    for c in a.columns.drop(["subject", "mrs"]):
        x, y = a[c].to_numpy(float), b[c].to_numpy(float)
        d = np.where(np.isnan(x) & np.isnan(y), 0.0, np.abs(x - y))
        n, mx = acc.get(c, (0, 0.0))
        acc[c] = (n + int((d > 1e-9).sum()), max(mx, float(np.nanmax(d))))
pd.DataFrame([(c, n, 900, f"{mx:.3g}") for c, (n, mx) in acc.items() if n],
             columns=["column", "suites_different", "suites", "max_abs_diff"]).to_csv(OUT, index=False)
