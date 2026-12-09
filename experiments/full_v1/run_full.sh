#!/usr/bin/env bash
# Full v1 experiment (Team 2): suites -> scores -> meta-metrics -> report.
#
#   bash run_full.sh smoke     # ~minutes: 1 seed, k=25, 5 suites per m; prints a runtime estimate
#   bash run_full.sh full      # the real run (resumable: rerun the same command after a crash)
#   bash run_full.sh meta      # only recompute meta-metrics / tables from existing scores
#
# Env: MTEVAL_DATA_DIR (default /home/intekcom/mteval_1/data_duc), JOBS (parallel subjects, default 4),
#      PY (python, default ../../.venv/bin/python)
set -euo pipefail
cd "$(dirname "$0")"
MODE=${1:-smoke}
export MTEVAL_DATA_DIR=${MTEVAL_DATA_DIR:-/home/intekcom/mteval_1/data_duc}
PY=${PY:-../../.venv/bin/python}
export JOBS=${JOBS:-4}
if [[ $MODE == smoke ]]; then export MTEVAL_OUT_DIR=$PWD/results_smoke; else export MTEVAL_OUT_DIR=$PWD/results; fi
mkdir -p "$MTEVAL_OUT_DIR/logs"
LOG=$MTEVAL_OUT_DIR/logs/run_$(date +%Y%m%d_%H%M%S)_$MODE.log
exec > >(tee -a "$LOG") 2>&1

echo "== $(date) mode=$MODE jobs=$JOBS data=$MTEVAL_DATA_DIR out=$MTEVAL_OUT_DIR"
# Provenance: code version, environment, data version (no git identity is read or written)
{
  echo "commit: $(git rev-parse HEAD 2>/dev/null || echo unknown)"
  echo "dirty files:"; git status --short 2>/dev/null | head -50
  echo "python: $($PY --version 2>&1)"
  echo "host: $(hostname)  cpus: $(nproc)"
} > "$MTEVAL_OUT_DIR/provenance.txt"
$PY -m pip freeze > "$MTEVAL_OUT_DIR/pip_freeze.txt" 2>/dev/null || true
echo "-- checking data manifests"
(cd / && sha256sum -c --quiet "$MTEVAL_DATA_DIR/manifests.sha256") && echo "data OK" \
  || { echo "!! data manifests changed: stop (somebody modified the packages?)"; exit 1; }
cp "$MTEVAL_DATA_DIR/manifests.sha256" "$MTEVAL_OUT_DIR/"

if [[ $MODE != meta ]]; then
  echo "-- step 1: suites"
  if [[ $MODE == smoke ]]; then $PY make_suites.py --smoke; else $PY make_suites.py; fi

  echo "-- step 2: scores ($JOBS subjects in parallel; large subjects first)"
  TIMER=""; [[ -x /usr/bin/time ]] && TIMER="/usr/bin/time -v"
  printf '%s\n' sqlite duckdb z3 grep print_tokens print_tokens2 schedule schedule2 tcas replace totinfo |
    xargs -P "$JOBS" -I{} bash -c "$TIMER $PY score_metrics.py --subject {} > $MTEVAL_OUT_DIR/logs/score_{}.log 2>&1 \
      && echo '   done {}' || echo '   FAILED {} (see logs/score_{}.log)'"
  grep -h -E "Maximum resident|Elapsed" "$MTEVAL_OUT_DIR"/logs/score_*.log 2>/dev/null | sort | uniq -c | head -30 || true
fi

if [[ $MODE == smoke ]]; then
  echo "-- smoke: runtime estimate for the full run"
  $PY - <<'EOF'
import json, os, glob
out = os.environ["MTEVAL_OUT_DIR"]
total = 0.0
for d in sorted(glob.glob(f"{out}/scores/*/")):
    name = os.path.basename(d.rstrip("/"))
    t = json.load(open(f"{d}/timing.json")) if os.path.exists(f"{d}/timing.json") else {}
    secs = sum(t.values())
    # full = 3 seeds x 100 suites (vs 1 x 5) and k in {25,50,100} (cost ~ k: 175/25 = 7x)
    est = secs * (3 * 100 / 5) * 7
    total += est
    slow = ", ".join(f"{k} {v:.0f}s" for k, v in list(t.items())[:3])
    print(f"   {name:14s} smoke {secs:7.1f}s  -> full ~{est/3600:6.1f} h   slowest: {slow}")
print(f"   TOTAL ~{total/3600:.1f} CPU-hours; wall-clock ~{total/3600/int(os.environ.get('JOBS', 4)):.1f} h with JOBS={os.environ.get('JOBS', 4)}")
EOF
  echo "== smoke finished: $(date). Log: $LOG"
  exit 0
fi

echo "-- step 3: meta-metrics"
$PY meta_eval.py --jobs "$JOBS"
echo "== finished $(date). Report: $MTEVAL_OUT_DIR/meta/report.md   Log: $LOG"
