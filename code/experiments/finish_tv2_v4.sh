#!/bin/bash
# Combine the TV2 evaluation after the 07/12/2026 SQLite / DuckDB re-upload and run the analysis. Run from code/:
#     bash experiments/finish_tv2_v4.sh
# Needs: experiments/outputs/tv2_eval_v4_sqlite (run_tv2_meta_eval.py --subjects sqlite), the DuckDB shards from
# run_tv2_v4_duckdb.sh, and tv2_eval_v3b (the 7 SIR programs: their packages did not change, so those results are reused).
set -eu
PY=../.venv/bin/python
O=experiments/outputs
N=$(ls "$O/tv2_eval_v4_duckdb_shards" | head -1 | sed 's/.*of//')
test "$(ls "$O/tv2_eval_v4_duckdb_shards" | wc -l)" = "$N" || { echo "DuckDB: not all $N shards finished"; exit 1; }
test -f "$O/tv2_eval_v4_sqlite/run_info.json" || { echo "SQLite run missing"; exit 1; }

# 1. the 7 SIR programs out of the old full run
$PY - <<'EOF'
import json
from pathlib import Path
import pandas as pd
src, dst = Path("experiments/outputs/tv2_eval_v3b"), Path("experiments/outputs/tv2_eval_v4_sir")
sir = ["tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2"]
dst.mkdir(exist_ok=True)
pd.read_csv(src / "meta.csv").query("subject in @sir").to_csv(dst / "meta.csv", index=False)
pd.read_csv(src / "suites.csv.gz").query("subject in @sir").to_csv(dst / "suites.csv.gz", index=False)
i = json.loads((src / "run_info.json").read_text())
i["subjects"] = {s: v for s, v in i["subjects"].items() if s in sir}
i["params"]["subjects"] = sir
i["params"].pop("metrics", None)
i.pop("merged_from", None)
(dst / "run_info.json").write_text(json.dumps(i, indent=2, default=str))
print("SIR:", sir)
EOF

# 2. DuckDB shards -> one folder
$PY experiments/merge_tv2_runs.py "$O/tv2_eval_v4_duckdb" "$O"/tv2_eval_v4_duckdb_shards/*
# 3. everything
$PY experiments/merge_tv2_runs.py "$O/tv2_eval_v4" "$O/tv2_eval_v4_sir" "$O/tv2_eval_v4_sqlite" "$O/tv2_eval_v4_duckdb"
cp "$O/tv2_eval_v3b/seeded_meta.csv" "$O/tv2_eval_v3b/seeded_info.json" "$O/tv2_eval_v4/"   # seeded faults: SIR only, unchanged
$PY experiments/analyze_tv2_meta_eval.py --inp "$O/tv2_eval_v4"
$PY experiments/summarize_tv2_eval.py "$O/tv2_eval_v4" > "$O/tv2_eval_v4/summary.txt"
echo "done: $O/tv2_eval_v4/summary.txt"
