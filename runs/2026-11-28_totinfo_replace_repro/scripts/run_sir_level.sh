#!/usr/bin/env bash
# Rebuild one SIR program of MTEval (factory/release_v1 @9409244) from scratch: pairs, build, list, cov, clean, kill, faults.
# usage: [GEN_ONLY=1] run_sir_level.sh L1 PROG IMAGE CPU        (PROG: totinfo | replace)
# Container flags follow run_sir_prog.sh (phases) and run_faults.sh (faults); only the container names and paths differ.
# The scripts expect $HOME/sir_build and $HOME/sir_mirror: here $R/<level>.
set -u
LV=$1; P=$2; IMG=$3; CPU=$4
R=$HOME/IT5440/mteval_repro; H=$R/$LV; X=$H/sir_mirror/x; U="$(id -u):$(id -g)"
D=$H/sir_build/pairs/${P}_xie; LOG=$R/logs/${LV}_${P}_pipeline.log
x=""; [ "$P" = replace ] && x="-D_POSIX_C_SOURCE=200112L"
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
say "start $LV $P image=$IMG id=$(docker image inspect -f '{{.Id}}' "$IMG") cpu=$CPU"
if [ ! -s "$D/pairs.json" ]; then
  # pairs: sir_gen.py with its default seed; original program built like faultmatrix.py (gcc -std=gnu89 -w -O0 -lm)
  docker run --rm --name "vietnnq-$P-$LV-gen" --cpuset-cpus "$CPU" --memory 2g -u "$U" \
    -v "$H/sir_build:/w" -v "$X/$P:/sir:ro" -v "$X/$P/inputs:/inputs:ro" --entrypoint bash "$IMG" -c \
    "set -e; mkdir -p /w/gen/$P /w/pairs/${P}_xie && cd /w/gen/$P && cp /sir/source.alt/source.orig/*.[ch] . && gcc -std=gnu89 -w -O0 $x *.c -o orig.exe -lm && python3 /w/scripts/sir_gen.py $P /sir/testplans.alt/universe /inputs /w/gen/$P/orig.exe /w/pairs/${P}_xie" \
    >> "$LOG" 2>&1 || { say "FAILED gen"; exit 1; }
  say "pairs: $(python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))))" "$D/pairs.json")"
fi
[ "${GEN_ONLY:-0}" = 1 ] && exit 0
for ph in build list cov clean kill; do
  docker run --rm --name "vietnnq-$P-$LV-$ph" --cpuset-cpus "$CPU" --memory 2g -u "$U" \
    -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS="$x" -e MULL_CFG=/w/scripts/mull_all.yml \
    -v "$H/sir_build:/w" -v "$X/$P/source.alt/source.orig:/src:ro" -v "$X/$P/inputs:/inputs:ro" \
    --entrypoint python3 "$IMG" /w/scripts/sir_pipeline.py "$ph" "/w/pairs/${P}_xie" >> "$LOG" 2>&1 || { say "FAILED $ph"; exit 1; }
  say "$ph done"
done
docker run --rm --name "vietnnq-$P-$LV-faults" --cpuset-cpus "$CPU" --memory 2g -u "$U" \
  -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS="$x" \
  -v "$H/sir_build:/w" -v "$X/$P/source.alt/source.orig:/src:ro" -v "$X/$P/inputs:/inputs:ro" \
  -v "$X/$P/versions.alt/versions.orig:/vers:ro" \
  --entrypoint python3 "$IMG" /w/scripts/sir_pipeline.py faults "/w/pairs/${P}_xie" >> "$LOG" 2>&1 || { say "FAILED faults"; exit 1; }
say "DONE $LV $P"
