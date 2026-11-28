#!/usr/bin/env bash
# Rebuild MTEval tcas (factory/release_v1 @9409244) for one level, from scratch: pairs, build, list, cov, clean, kill, faults.
# usage: run_level.sh L1|L2 IMAGE CPU      (scripts expect $HOME/sir_build and $HOME/sir_mirror: here $R/<level>)
# Docker commands follow run_faults.sh (tcas) and run_tcas.sh of the repo; only the container names and paths differ.
set -u
LV=$1; IMG=$2; CPU=$3
R=$HOME/IT5440/mteval_repro; H=$R/$LV; X=$H/sir_mirror/x; U="$(id -u):$(id -g)"
LOG=$R/logs/${LV}_pipeline.log
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
say "start $LV image=$IMG id=$(docker image inspect -f '{{.Id}}' "$IMG") cpu=$CPU"
mkdir -p "$H/sir_build/out/tcas_xie"
if [ ! -s "$H/sir_build/out/tcas_xie/pairs.json" ]; then
  # pairs: gen_tcas_xie.py with its default seed; original program built with gcc -std=gnu89 -w -O0 in the image
  docker run --rm --name "vietnnq-tcas-$LV-gen" --cpuset-cpus "$CPU" --memory 2g -u "$U" \
    -v "$H/sir_build:/w" -v "$X/tcas:/sir:ro" --entrypoint bash "$IMG" -c \
    "set -e; mkdir -p /w/gen/orig && cd /w/gen/orig && cp /sir/source.alt/source.orig/tcas.c . && gcc -std=gnu89 -w -O0 tcas.c -o orig.exe && python3 /w/scripts/gen_tcas_xie.py /sir/testplans.alt/universe /w/gen/orig/orig.exe /w/out/tcas_xie" \
    >> "$LOG" 2>&1 || { say "FAILED gen"; exit 1; }
  say "pairs: $(python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))))" "$H/sir_build/out/tcas_xie/pairs.json")"
fi
docker run --rm --name "vietnnq-tcas-$LV-main" --cpuset-cpus "$CPU" --memory 2g -u "$U" \
  -v "$H/sir_build:/w" -v "$X/tcas/source.alt/source.orig:/src:ro" \
  --entrypoint bash "$IMG" /w/scripts/run_tcas.sh >> "$LOG" 2>&1 || { say "FAILED run_tcas.sh"; exit 1; }
say "run_tcas.sh done (build list cov clean kill)"
docker run --rm --name "vietnnq-tcas-$LV-faults" --cpuset-cpus "$CPU" --memory 2g -u "$U" \
  -v "$H/sir_build:/w" -v "$X/tcas/source.alt/source.orig:/src:ro" -v "$X/tcas/versions.alt/versions.orig:/vers:ro" \
  --entrypoint python3 "$IMG" /w/scripts/sir_tcas_pipeline.py faults /src /w/out/tcas_xie >> "$LOG" 2>&1 || { say "FAILED faults"; exit 1; }
say "DONE $LV"
