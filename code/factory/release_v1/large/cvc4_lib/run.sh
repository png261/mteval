#!/usr/bin/env bash
# CVC4 B-E1 with the population incl. libcvc4.so (mull-runner --ld-search-path; deviation from the artifact, Chi OK 28/11).
# Same step as ~/mc_build/run_be1.sh, data dir rq2/data/cvc4_lib.  usage: run.sh <cpuset> <workers> K_LO K_HI
cpus=$1; wk=$2; lo=$3; hi=$4; R=$HOME/mc-validity; D=$R/rq2/data/cvc4_lib
log=$HOME/chi/cvc4_lib/mutants_k${lo}-${hi}.txt
echo "== start cvc4_lib $(date -Is) commit=$(git -C "$R" rev-parse --short HEAD) cpus=$cpus workers=$wk mem=8g K_LO=$lo K_HI=$hi" >> "$log"
docker run --rm --cpuset-cpus "$cpus" --memory 8g --ulimit core=1 -u "$(id -u):$(id -g)" -e HOME=/tmp \
  -v "$R:$R" -w "$D" -e SUBJ=cvc4 -e K_LO="$lo" -e K_HI="$hi" \
  --entrypoint python3 dc_cvc4 "$R/common/code/mull/mull_km.py" run "$D" "$wk" >> "$log" 2>&1
echo "== end cvc4_lib $(date -Is) exit=$?" >> "$log"
