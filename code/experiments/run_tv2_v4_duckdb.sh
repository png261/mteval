#!/bin/bash
# Run the TV2 meta-metric evaluation of DuckDB (Zenodo package of 07/12/2026: 14,328 mutants) as N parallel shards.
# Each shard writes its own folder when it finishes, so a shard that already finished survives a shutdown; rerun the
# script and it skips the finished shards. Run from code/:
#     bash experiments/run_tv2_v4_duckdb.sh [N=10]
# Then:  bash experiments/finish_tv2_v4.sh
set -u
N=${1:-10}
PY=../.venv/bin/python
O=experiments/outputs
mkdir -p "$O/tv2_eval_v4_duckdb_shards" /tmp/tv2_v4_logs
for i in $(seq 0 $((N - 1))); do
  out="$O/tv2_eval_v4_duckdb_shards/s${i}of${N}"
  if [ -f "$out/run_info.json" ]; then echo "shard $i/$N already done"; continue; fi
  $PY -u experiments/run_tv2_meta_eval.py --subjects duckdb --jobs 1 --shard "$i/$N" --out "$out" \
      > "/tmp/tv2_v4_logs/duckdb_s${i}.log" 2>&1 &
done
wait
ls "$O/tv2_eval_v4_duckdb_shards" | wc -l | xargs echo "finished shards:"
