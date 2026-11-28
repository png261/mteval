#!/usr/bin/env bash
# print_tokens: as run_stability3.sh, but kill_repeat.py works on a view of the pipeline directory (make_view.py stab):
#   TAG=m: the records of every mutant except SKIP (m45: its sides hit the 16 MB stdout cap after ~1.8 s, ~5 h per pass);
#   TAG=f: no mutant, the faults/ folder only (run once the pipeline's faults phase is done).
# Shards write $R/stability3/L3_<prog>/shard_<TAG><i>.jsonl|log, which stab_post3.sh merges with the other shards.
# usage: [SKIP=45] [CPUS="c0 c1 ..."] run_stability3v.sh R PROG N FIRST_CPU TAG   (CPUS: as in run_stability3.sh)
set -eu
RR=$1; P=$2; N=$3; C0=$4; TAG=$5; LV=L3
read -ra CS <<< "${CPUS:-}"
[ ${#CS[@]} -eq 0 ] || [ ${#CS[@]} -eq "$N" ] || { echo "CPUS must list $N cores"; exit 1; }
R=$HOME/IT5440/mteval_repro; H=$R/$LV; X=$H/sir_mirror/x; U="$(id -u):$(id -g)"; S=$R/stability3; O=$S/${LV}_$P
D=$H/sir_build/pairs/${P}_xie; V=${P}_stab_$TAG
mkdir -p "$O"
cp "$R/notes/kill_repeat.py" "$H/sir_build/scripts/kill_repeat.py"
case $TAG in
  m) ids=$(python3 -c "
import json, sys
skip = {int(x) for x in sys.argv[2].split(',') if x}
print(','.join(str(m['k']) for m in json.load(open(sys.argv[1] + '/mutants_all.json')) if m['k'] not in skip))" "$D" "${SKIP:-45}")
     python3 "$R/notes/make_view.py" "$D" "$H/sir_build/pairs/$V" stab "$ids" > "$O/view_$TAG.json" ;;
  f) python3 "$R/notes/make_view.py" "$D" "$H/sir_build/pairs/$V" stab "" --faults > "$O/view_$TAG.json" ;;
  *) echo "TAG must be m or f"; exit 1 ;;
esac
for i in $(seq 0 $((N - 1))); do
  c=$((C0 + i)); [ ${#CS[@]} -eq 0 ] || c=${CS[$i]}
  tmux new-session -d -s "vietnnq-stab3-$P-$TAG$i" "docker run --rm --name vietnnq-stab3-$P-$TAG$i --cpuset-cpus $c --memory 2g -u $U \
    -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS= -e MULL_CFG=/w/scripts/mull_all.yml \
    -v $H/sir_build:/w:ro -v $X/$P/inputs:/inputs:ro -v $S:$S --entrypoint python3 dc_sqlite:latest \
    /w/scripts/kill_repeat.py sir /w/pairs/$V $RR $i $N $O/shard_$TAG$i.jsonl > $O/shard_$TAG$i.log 2>&1"
done
