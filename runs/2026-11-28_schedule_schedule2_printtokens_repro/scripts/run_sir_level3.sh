#!/usr/bin/env bash
# Rebuild one SIR program of MTEval from scratch with fix/audit-22-11 @17054f6: pairs, build, list, cov, clean, kill,
# faults. HOME of the factory scripts = $R/L3 (scripts copied from src_17054f6/factory/release_v1/sir).
# usage: [GEN_ONLY=1] [LV=L3] [MIRROR=dir] [NOTE=text] run_sir_level3.sh PROG IMAGE CPU   (PROG: schedule | schedule2 | printtokens)
# Container flags follow run_sir_prog.sh (phases) and run_faults.sh (faults); only the container names and paths differ.
# Original program for the pairs: schedule as run_schedule_r0999.sh (gcc -w -O0), the others as faultmatrix.py
# (gcc -std=gnu89 -w -O0). LV=L3b is the schedule2 run with sir_gen.py patched back to ratio 1.00 (see README).
set -u
P=$1; IMG=$2; CPU=$3; LV=${LV:-L3}
R=$HOME/IT5440/mteval_repro; H=$R/$LV; X=${MIRROR:-$H/sir_mirror/x}; U="$(id -u):$(id -g)"
D=$H/sir_build/pairs/${P}_xie; LOG=$R/logs/${LV}_${P}_pipeline.log
x=""                                    # EXTRA_CFLAGS: run_sir_prog.sh sets one only for replace
std="-std=gnu89"; [ "$P" = schedule ] && std=""
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
say "start $LV $P image=$IMG id=$(docker image inspect -f '{{.Id}}' "$IMG") cpu=$CPU code=$(git -C "$R/src_17054f6" rev-parse --short HEAD)${NOTE:+ note=$NOTE}"
if [ ! -s "$D/pairs.json" ]; then
  # pairs: sir_gen.py with its default seed
  docker run --rm --name "vietnnq-$P-$LV-gen" --cpuset-cpus "$CPU" --memory 2g -u "$U" \
    -v "$H/sir_build:/w" -v "$X/$P:/sir:ro" -v "$X/$P/inputs:/inputs:ro" --entrypoint bash "$IMG" -c \
    "set -e; mkdir -p /w/gen/$P /w/pairs/${P}_xie && cd /w/gen/$P && cp /sir/source.alt/source.orig/*.[ch] . && gcc $std -w -O0 *.c -o orig.exe -lm && python3 /w/scripts/sir_gen.py $P /sir/testplans.alt/universe /inputs /w/gen/$P/orig.exe /w/pairs/${P}_xie" \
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
