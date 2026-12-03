#!/usr/bin/env bash
# schedule rerun with Xie MR1/MR2 ratio 0.999 (27/11/2026): regenerate pairs (same seed), then build list cov clean kill
# on core ${SIR_CPU:-26}. The ratio-1.00 data is kept in pairs/schedule_xie_r100_20261124.
set -u
cd $HOME/sir_build
S=$HOME/sir_mirror/x/schedule; C=${SIR_CPU:-26}; O=pairs/schedule_xie
echo "== schedule r0.999 start $(date -Is) core $C"
mkdir -p $O work/schedule_orig
docker run --rm --name chi-sir-schedule-gen --cpuset-cpus $C --memory 2g -u $(id -u):$(id -g) \
  -v $HOME/sir_build:/w -v $S/source.alt/source.orig:/src:ro -v $S/inputs:/inputs:ro -v $S/testplans.alt:/tp:ro \
  --entrypoint bash dc_sqlite -c "gcc -w -O0 -o /w/work/schedule_orig/schedule /src/schedule.c -lm && \
    python3 /w/scripts/sir_gen.py schedule /tp/universe /inputs /w/work/schedule_orig/schedule /w/$O" \
  || { echo "FAILED schedule gen"; exit 1; }
SIR_CPU=$C bash scripts/run_sir_prog.sh schedule build list cov clean kill
echo "== schedule r0.999 end $(date -Is) rc=$?"
