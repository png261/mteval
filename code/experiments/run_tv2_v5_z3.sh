#!/bin/bash
# Full TV2 evaluation (+ C_line) on the Z3 package, one process per scenario shard. Run from code/:
#     bash experiments/run_tv2_v5_z3.sh 8     # 8 shards (Z3 has 8 scenarios); then merge_tv2_runs.py over the shards
# Z3 is large (306,700 lines, 584,546 branches): ~40 min per shard at k=25 and k=100, 200 suites, seeds 0,1.
set -eu
N=${1:-8}
O=experiments/outputs/tv2_eval_v5_z3
mkdir -p "$O" /tmp/tv2_v5_logs
for i in $(seq 0 $((N - 1))); do
  ../.venv/bin/python -u experiments/run_tv2_meta_eval.py --subjects z3 --jobs 1 --shard "$i/$N" --out "$O/s${i}of${N}" > "/tmp/tv2_v5_logs/z3_$i.log" 2>&1 &
done
wait
