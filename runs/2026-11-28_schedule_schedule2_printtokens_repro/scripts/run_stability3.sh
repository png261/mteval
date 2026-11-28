#!/usr/bin/env bash
# Re-run every kill and seeded-fault cell of one rebuilt program R more times (kill_repeat.py of
# ../../2026-11-28_kill_stability/scripts), sharded over cores, one container per shard, as run_stability.sh there.
# usage: [LV=L3] [MIRROR=dir] [CPUS="c0 c1 ..."] run_stability3.sh R PROG N FIRST_CPU
#   shards 0..N-1 on cores FIRST_CPU..FIRST_CPU+N-1, or on the N cores listed in CPUS (added after the schedule run, which
#   used cores 4-11; schedule2 used CPUS because the free cores were not contiguous)
# schedule2 is re-run in LV=L3b (the run whose follow-ups are those of the Zenodo package), with MIRROR=L3's mirror.
set -u
RR=$1; P=$2; N=$3; C0=$4; LV=${LV:-L3}
read -ra CS <<< "${CPUS:-}"
[ ${#CS[@]} -eq 0 ] || [ ${#CS[@]} -eq "$N" ] || { echo "CPUS must list $N cores"; exit 1; }
R=$HOME/IT5440/mteval_repro; H=$R/$LV; X=${MIRROR:-$H/sir_mirror/x}; U="$(id -u):$(id -g)"; S=$R/stability3; O=$S/${LV}_$P
mkdir -p "$O"
cp "$R/notes/kill_repeat.py" "$H/sir_build/scripts/kill_repeat.py"
for i in $(seq 0 $((N - 1))); do
  c=$((C0 + i)); [ ${#CS[@]} -eq 0 ] || c=${CS[$i]}
  tmux new-session -d -s "vietnnq-stab3-$P-$i" "docker run --rm --name vietnnq-stab3-$P-$i --cpuset-cpus $c --memory 2g -u $U \
    -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS= -e MULL_CFG=/w/scripts/mull_all.yml \
    -v $H/sir_build:/w:ro -v $X/$P/inputs:/inputs:ro -v $S:$S --entrypoint python3 dc_sqlite:latest \
    /w/scripts/kill_repeat.py sir /w/pairs/${P}_xie $RR $i $N $O/shard$i.jsonl > $O/shard$i.log 2>&1"
done
