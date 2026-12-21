#!/usr/bin/env bash
# Reproduce MTEval from the released packages (docs/REPRODUCIBILITY.md, levels 1-3).
#
#   tools/repro/reproduce_all.sh [--quick | --full]        run from anywhere; works in code/Dockerfile's image
#
#   --quick (default, about 30 min): CI checks; download, validate and audit tcas and tot_info; rerun the evaluation for
#           tcas and compare every tau with the committed paper run.
#   --full  (hours, 2.2 GB download): the same for all 11 subjects (about 17 CPU-hours of scoring; JOBS in parallel).
#
# Environment: MTEVAL_DATA_DIR (packages, default ~/mteval-data), MTEVAL_OUT_DIR (rerun output, default
# experiments/outputs/repro_<time>), JOBS (subjects scored in parallel, default 2).
# Exit status 0 only if every step passed and every recomputed value matches the paper run.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."          # code/
PY=${PYTHON:-python3}
MODE=${1:---quick}
ALL="tcas totinfo replace schedule schedule2 print_tokens print_tokens2 grep sqlite duckdb z3"
case "$MODE" in
  --quick) CHECK="tcas totinfo"; SCORE="tcas" ;;
  --full)  CHECK="$ALL";          SCORE="$ALL" ;;
  *) echo "usage: $0 [--quick | --full]" >&2; exit 2 ;;
esac
export MTEVAL_DATA_DIR=${MTEVAL_DATA_DIR:-$HOME/mteval-data}
export MTEVAL_OUT_DIR=${MTEVAL_OUT_DIR:-$PWD/experiments/outputs/repro_$(date +%Y%m%d_%H%M%S)}
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
JOBS=${JOBS:-2}
mkdir -p "$MTEVAL_DATA_DIR" "$MTEVAL_OUT_DIR"
# absolute paths: step 3 runs from experiments/full_v1, where a relative path would mean something else
MTEVAL_DATA_DIR=$(cd "$MTEVAL_DATA_DIR" && pwd); MTEVAL_OUT_DIR=$(cd "$MTEVAL_OUT_DIR" && pwd)
case "$MTEVAL_OUT_DIR/" in "$PWD/experiments/full_v1/results/"*)
  echo "MTEVAL_OUT_DIR must not be the committed results ($MTEVAL_OUT_DIR): they are the reference" >&2; exit 2 ;;
esac
step() { printf '\n=== %s  [%s]\n' "$1" "$(date +%T)"; }

step "1/4 Framework: tests, lint, types, registry (as CI)"
$PY -m pytest -q
$PY -m ruff check mteval tests tools experiments
$PY -m mypy
$PY tools/docs/generate_registry_reference.py --check

step "2/4 Dataset: download, validate against schema v1, audit  ($CHECK)"
for s in $CHECK; do
  $PY -m mteval.cli dataset download "$s"
  $PY -m mteval.cli dataset validate "$s" --verify-hashes
  $PY -m mteval.cli dataset audit "$s" --skip-exec --json "$MTEVAL_OUT_DIR/audit_$s.json" > "$MTEVAL_OUT_DIR/audit_$s.log" \
    || { cat "$MTEVAL_OUT_DIR/audit_$s.log"; exit 1; }
  echo "audit $s: $(grep -E '[0-9]+ error\(s\)' "$MTEVAL_OUT_DIR/audit_$s.log" | tail -1)"
done
for s in $SCORE; do $PY -m mteval.cli dataset download "$s" > /dev/null; done

step "3/4 Paper results: suites, scores, meta-evaluation  ($SCORE; output $MTEVAL_OUT_DIR)"
cd experiments/full_v1
$PY make_suites.py --subjects $SCORE
printf '%s\n' $SCORE | xargs -P "$JOBS" -I{} sh -c "$PY score_metrics.py --subject {} > \"$MTEVAL_OUT_DIR/score_{}.log\" 2>&1 \
  || { echo 'scoring {} failed, see $MTEVAL_OUT_DIR/score_{}.log'; exit 255; }"
$PY meta_eval.py --subjects $SCORE
cd ../..

step "4/4 Compare with the committed paper run (experiments/full_v1/results/meta/tau_all.csv)"
$PY tools/repro/compare_results.py "$MTEVAL_OUT_DIR" --subjects $SCORE

step "Done: every check passed and every recomputed value matches the paper run"
