#!/usr/bin/env bash
# Wait until the full run (scoring + meta_eval) has finished, then write results/SUMMARY.md
# and results/results_bundle_<time>.tar.gz. Start it once in the background:
#
#   nohup bash wait_and_summarize.sh > results/logs/summary_waiter.log 2>&1 &
#
# Checks every 5 minutes; gives up after 24 h. If the run stopped without a report, it still
# writes a summary of whatever exists (and says so).
set -u
cd "$(dirname "$0")"
export MTEVAL_DATA_DIR=${MTEVAL_DATA_DIR:-/home/intekcom/mteval_1/data_duc}
export MTEVAL_OUT_DIR=$PWD/results
PY=${PY:-../../.venv/bin/python}
START=$(date +%s)
echo "[waiter] started $(date)"
while :; do
  busy=$(pgrep -fc "score_metrics.py --subject|meta_eval.py|run_full.sh full" || true)
  if [[ ${busy:-0} -eq 0 ]]; then
    sleep 60   # let the last files close
    if [[ -f results/meta/report.md ]]; then echo "[waiter] run finished $(date)";
    else echo "[waiter] WARNING: no run active and no report.md — summarising what exists"; fi
    nice -n 10 $PY summarize.py && echo "[waiter] done $(date)"
    exit 0
  fi
  if (( $(date +%s) - START > 86400 )); then echo "[waiter] gave up after 24 h"; exit 1; fi
  sleep 300
done
