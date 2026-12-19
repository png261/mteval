#!/usr/bin/env bash
# Combo run: the parts of the paper not covered by the main run.
#   1. cost of every metric (time, memory)                      -> IV-C Đ3, VI-A
#   2. Figure 2 by MR combination (median + IQR over combos)    -> V-B, Hình 2
#   3. Delta-tau vs cov_line per m, Holm within each subject    -> V-B Lưu ý
# The main results/ folder is only READ; everything is written to results_combo/.
#
#   bash run_combo.sh smoke    # ~10-20 min: tcas cost + 1 seed x 2 suites/combination; prints a runtime estimate
#   bash run_combo.sh full     # the full combo run (resumable: rerun the same command after a crash)
#   bash run_combo.sh meta     # only recompute tables / figure / summary from existing scores
#
# Env: MTEVAL_DATA_DIR, JOBS (parallel subjects, default 4), PY, N_COMBO (default 25), METRICS (space separated)
set -euo pipefail
cd "$(dirname "$0")"
MODE=${1:-smoke}
export MTEVAL_DATA_DIR=${MTEVAL_DATA_DIR:-$(cd ../../.. && pwd)/data}
PY=${PY:-../../.venv/bin/python}
export JOBS=${JOBS:-4}
N_COMBO=${N_COMBO:-25}
METRICS=${METRICS:-"C_random C_line C_branch C_func MC_line MC_branch MC_func MC_perMR BCMD SCMD C_hit_diff BFHD SFHD MTcov_suite TD_levenshtein TD_lexical TD_tfidf TSDm A_kMR2_line"}
if [[ $MODE == smoke ]]; then export MTEVAL_OUT_DIR=$PWD/results_combo_smoke; else export MTEVAL_OUT_DIR=$PWD/results_combo; fi
[[ -d results/scores ]] || { echo "!! main run results/ not found here: run from code/experiments/full_v1"; exit 1; }
mkdir -p "$MTEVAL_OUT_DIR/logs"
LOG=$MTEVAL_OUT_DIR/logs/combo_$(date +%Y%m%d_%H%M%S)_$MODE.log
exec > >(tee -a "$LOG") 2>&1
T0=$(date +%s)
echo "== $(date) mode=$MODE jobs=$JOBS n_combo=$N_COMBO out=$MTEVAL_OUT_DIR"
{
  echo "commit: $(git rev-parse HEAD 2>/dev/null || echo unknown)"
  echo "dirty files:"; { git status --short 2>/dev/null || true; } | head -50
  echo "python: $($PY --version 2>&1)"; echo "host: $(hostname)  cpus: $(nproc)"
  echo "n_combo: $N_COMBO"; echo "metrics: $METRICS"
} > "$MTEVAL_OUT_DIR/provenance.txt"
$PY -m pip freeze > "$MTEVAL_OUT_DIR/pip_freeze.txt" 2>/dev/null || true
(cd / && sha256sum -c --quiet "$MTEVAL_DATA_DIR/manifests.sha256") && echo "data OK" \
  || { echo "!! data manifests changed: stop"; exit 1; }

ORDER="duckdb sqlite grep z3 print_tokens print_tokens2 schedule schedule2 tcas replace totinfo"

if [[ $MODE == smoke ]]; then
  echo "-- smoke: cost (tcas, 5 suites)"
  $PY profile_cost.py --subject tcas --n 5 > "$MTEVAL_OUT_DIR/logs/cost_tcas.log" 2>&1 && echo "   cost OK" || echo "   cost FAILED"
  echo "-- smoke: combo suites + scores (1 seed, 2 suites per combination)"
  $PY make_suites_combo.py --smoke
  printf '%s\n' $ORDER | xargs -P "$JOBS" -I{} bash -c \
    "$PY score_metrics.py --subject {} --only $METRICS > $MTEVAL_OUT_DIR/logs/score_{}.log 2>&1 && echo '   done {}' || echo '   FAILED {}'"
  $PY - <<EOF
import json, os, glob
out = os.environ["MTEVAL_OUT_DIR"]; jobs = int(os.environ["JOBS"]); f = 3 * $N_COMBO / 2
rows = []
for d in sorted(glob.glob(f"{out}/scores/*/")):
    t = json.load(open(f"{d}/timing.json")) if os.path.exists(f"{d}/timing.json") else {}
    rows.append((os.path.basename(d.rstrip("/")), sum(t.values()) * f))
for n, s in sorted(rows, key=lambda r: -r[1]):
    print(f"   {n:14s} full ~{s/3600:5.1f} h")
tot = sum(s for _, s in rows); big = max((s for _, s in rows), default=0)
print(f"   CPU ~{tot/3600:.1f} h; wall-clock ~{max(big, tot/jobs)/3600:.1f} h with JOBS={jobs} (bounded by the slowest subject)")
EOF
  echo "== smoke finished $(date). To run everything: bash run_combo.sh full"
  exit 0
fi

if [[ $MODE == full ]]; then
  echo "-- step 1: cost per metric (all subjects, $JOBS in parallel)"
  printf '%s\n' $ORDER | xargs -P "$JOBS" -I{} bash -c \
    "[[ -f $MTEVAL_OUT_DIR/cost/{}.csv ]] || $PY profile_cost.py --subject {} > $MTEVAL_OUT_DIR/logs/cost_{}.log 2>&1 \
     && echo '   cost done {}' || echo '   cost FAILED {} (logs/cost_{}.log)'"

  echo "-- step 2: Figure 2 from the main-run suites (fast; result available even if step 3 is stopped)"
  $PY meta_combo.py --source main --jobs "$JOBS" || echo "   meta (main) FAILED"
  $PY plot_fig2_combo.py --source main || echo "   plot (main) FAILED"

  echo "-- step 3: combo suites + scores ($N_COMBO per combination per seed, k = 100)"
  [[ -f $MTEVAL_OUT_DIR/suites/_summary.json ]] || $PY make_suites_combo.py --n-combo "$N_COMBO"
  printf '%s\n' $ORDER | xargs -P "$JOBS" -I{} bash -c \
    "$PY score_metrics.py --subject {} --only $METRICS > $MTEVAL_OUT_DIR/logs/score_{}.log 2>&1 \
     && echo '   done {}' || echo '   FAILED {} (logs/score_{}.log)'"
fi

echo "-- step 4: Figure 2 by combination + Delta-tau per m"
[[ -f $MTEVAL_OUT_DIR/meta/fig2_combo_summary_main.csv ]] || { $PY meta_combo.py --source main --jobs "$JOBS"; $PY plot_fig2_combo.py --source main; } || true
$PY meta_combo.py --source combo --jobs "$JOBS" || echo "   meta (combo) FAILED"
$PY plot_fig2_combo.py --source combo || echo "   plot (combo) FAILED"
echo "-- step 5: summary + bundle"
$PY combo_summary.py || echo "   summary FAILED"
echo "== finished $(date) in $(( ($(date +%s) - T0) / 60 )) min. Summary: $MTEVAL_OUT_DIR/COMBO_SUMMARY.md"
