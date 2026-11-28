#!/usr/bin/env bash
# After all kill_repeat.py shards of one program finished: merge them (stability_merge3.py = stability_merge.py plus
# SKIP_MUTANTS), cells that differ from Zenodo although stable (unflagged_vs_zenodo.py), mutant-level filter
# (mutant_filter.py); the last two are the scripts of ../../2026-11-28_kill_stability.
# usage: [SKIP_MUTANTS=45] stab_post3.sh LV PROG    -> $R/stability3/{stability,unflagged_vs_zenodo,mutant_filter}_PROG.json
set -eu
LV=$1; P=$2
R=$HOME/IT5440/mteval_repro; U="$(id -u):$(id -g)"; N=$R/notes; S=$R/stability3; D=$S/${LV}_$P
NEW=$R/pkg/${LV}_17054f6/$P/final/mteval_${P}_v1; REF=$R/ref/checkA_$P/mteval_${P}_v1; RAW=$R/$LV/sir_build/pairs/${P}_xie
n=$(ls "$D"/shard*.log | wc -l); d=$(grep -l "SHARD DONE" "$D"/shard*.log | wc -l)
[ "$n" = "$d" ] || { echo "only $d of $n shards done"; exit 1; }
dpy() { docker run --rm --name "vietnnq-$P-stabpost" --network none -u "$U" -e SKIP_MUTANTS="${SKIP_MUTANTS:-}" -v "$R:$R" -w "$R" \
  --entrypoint python3 evalpy:latest -I "$@"; }
dpy "$N/stability_merge3.py" "$D" "$RAW" "$NEW" "$REF" "$S/stability_$P.json" > "$S/stability_$P.txt"
dpy "$N/unflagged_vs_zenodo.py" "$S/stability_$P.json" "$RAW" "$NEW" "$REF" "$S/unflagged_vs_zenodo_$P.json" > "$S/unflagged_vs_zenodo_$P.txt"
dpy "$N/mutant_filter.py" "$S/stability_$P.json" "$NEW" "$REF" "$S/mutant_filter_$P.json" > "$S/mutant_filter_$P.txt"
cat "$S/stability_$P.txt" "$S/mutant_filter_$P.txt"
