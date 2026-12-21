#!/bin/bash
# Add the line-coverage baseline (C_line) to the existing 9-subject run (tv2_eval_v4): same seeds, so the suites are identical.
# SIR in one process, SQLite and DuckDB in N shards each. Run from code/:  bash experiments/run_tv2_v5_cline.sh [N=4]
set -u
N=${1:-4}
PY=../.venv/bin/python
O=experiments/outputs/tv2_eval_v5_cline
mkdir -p "$O" /tmp/tv2_v5_logs
SIR="tcas totinfo replace schedule schedule2 print_tokens print_tokens2"
[ -f "$O/sir/run_info.json" ] || $PY -u experiments/run_tv2_meta_eval.py --subjects $SIR --metrics C_line --jobs 7 --out "$O/sir" > /tmp/tv2_v5_logs/cline_sir.log 2>&1 &
for sub in sqlite duckdb; do
  for i in $(seq 0 $((N - 1))); do
    out="$O/${sub}_s${i}of${N}"
    [ -f "$out/run_info.json" ] || $PY -u experiments/run_tv2_meta_eval.py --subjects $sub --metrics C_line --jobs 1 --shard "$i/$N" --out "$out" > "/tmp/tv2_v5_logs/cline_${sub}_${i}.log" 2>&1 &
  done
done
wait
echo "C_line runs finished: $(ls $O | wc -l) folders"
