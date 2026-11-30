#!/bin/bash
# Analyses of 01/12/2026 on intekcom (mutant profile, seeded-fault diffs, ground-truth sensitivity), read-only on data.
# Every Python step runs in python:3.12-slim with the venv of ~/IT5440/mteval_repro (numpy, scipy, mteval deps), no
# network, pinned CPUs, memory cap; packages are mounted read-only.
#   bash run_bias.sh profile | diffs | sens NAME=PKG[,CORE] ... | check
set -u
W=$HOME/IT5440/mteval_bias_2026-12-01
R=$HOME/IT5440/mteval_repro
C=$HOME/.cache/mteval/subjects            # downloaded by a teammate: read only
U="$(id -u):$(id -g)"
CPUS=${CPUS:-12-15}
MEM=${MEM:-6g}
REF=$R/ref
X1=$R/L1/sir_mirror/x
X3=$R/L3/sir_mirror/x
STAB=$W/core                              # mutant_filter_<prog>.json of the 28/11 kill-stability re-runs

py() {  # py TAG script args...
  local tag=$1; shift
  docker run --rm --name "vietnnq-bias-$tag" --network none --cpuset-cpus "$CPUS" --memory "$MEM" -u "$U" \
    -e OPENBLAS_NUM_THREADS=1 -e OMP_NUM_THREADS=1 -e MKL_NUM_THREADS=1 -e HOME="$W" \
    -e MTEVAL_SRC="$W/src_main/code" -e SUITES -e SUITES_MR -e K -e BOOT \
    -v "$W:$W" -v "$R:$R:ro" -v "$C:$C:ro" -w "$W" --entrypoint "$R/venv_cache/venv/bin/python" \
    python:3.12-slim -I "$@"
}

SIR="tcas=$REF/checkA/mteval_tcas_v1 totinfo=$REF/checkA_totinfo/mteval_totinfo_v1 \
replace=$REF/checkA_replace/mteval_replace_v1 schedule=$REF/checkA_schedule/mteval_schedule_v1 \
schedule2=$REF/checkA_schedule2/mteval_schedule2_v1 printtokens=$REF/checkA_printtokens/mteval_printtokens_v1"
DBMS="sqlite=$C/sqlite duckdb=$C/duckdb"

case "${1:-}" in
  check)
    py check -c "import sys; sys.path.insert(0, '$W/src_main/code'); import mteval, numpy, scipy; print(mteval.__file__, numpy.__version__, scipy.__version__)" ;;
  profile)
    py profile scripts/mutant_profile.py results/profile $SIR $DBMS ;;
  diffs)
    py diffs scripts/seeded_diffs.py results/seeded tcas=$X1/tcas totinfo=$X1/totinfo replace=$X1/replace \
      schedule=$X3/schedule schedule2=$X3/schedule2 printtokens=$X3/printtokens ;;
  sens)
    shift; py "sens-$(echo "${1%%=*}" | tr -c 'a-z0-9\n' '-')" scripts/gt_sensitivity.py "${OUT:-results/sensitivity}" "$@" ;;
  run)  # run SCRIPT ARGS...: any other analysis script of this folder in the same image
    shift; py "run-$(basename "${1%.py}" | tr -c 'a-z0-9\n' '-')" "$@" ;;
  *) echo "usage: $0 check|profile|diffs|sens NAME=PKG[,CORE]...|run SCRIPT ARGS..."; exit 2 ;;
esac
