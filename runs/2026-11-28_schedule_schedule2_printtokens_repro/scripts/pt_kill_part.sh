#!/usr/bin/env bash
# print_tokens kill phase split over cores (28/11 22:15): the L3 pipeline (run_sir_level3.sh, core 15) spends ~5 h on
# m45 alone (its sides hit the 16 MB stdout cap after ~1.8 s and count as crashes, so the mutant is never stopped after
# 50 timeouts). Meanwhile the mutants after m45 run here, with the same image, flags and code: sir_pipeline.py kill on a
# view (make_view.py kill) whose mutants_all.json lists only part PART; the records land in the real mutants/ folder,
# and the pipeline, when it is done with m45, skips every mutant that has a record.
# The split is fixed once, at the first call (logs/L3_printtokens_parts.json: round-robin over the mutants after m45
# without a record, N parts), so parts started later never overlap.
# usage: pt_kill_part.sh PART CPU N
set -eu
PART=$1; CPU=$2; N=$3; P=printtokens; LV=L3
R=$HOME/IT5440/mteval_repro; H=$R/$LV; X=$H/sir_mirror/x; U="$(id -u):$(id -g)"
D=$H/sir_build/pairs/${P}_xie; V=$H/sir_build/pairs/${P}_part$PART; LOG=$R/logs/${LV}_${P}_part$PART.log
SPLIT=$R/logs/${LV}_${P}_parts.json
[ -s "$SPLIT" ] || python3 -c "
import json, os, sys
d, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
todo = [m['k'] for m in json.load(open(d + '/mutants_all.json')) if m['k'] > 45 and not os.path.exists(f'{d}/mutants/{m[\"k\"]}.json')]
json.dump({'n': n, 'parts': [todo[i::n] for i in range(n)]}, open(out, 'w'))" "$D" "$N" "$SPLIT"
ids=$(python3 -c "
import json, sys
s = json.load(open(sys.argv[1])); assert s['n'] == int(sys.argv[3]), 'N differs from the saved split'
print(','.join(map(str, s['parts'][int(sys.argv[2])])))" "$SPLIT" "$PART" "$N")
echo "$(date '+%F %T') part $PART/$N cpu $CPU mutants $ids" | tee -a "$LOG"
python3 "$R/notes/make_view.py" "$D" "$V" kill "$ids" | tee -a "$LOG"
tmux new-session -d -s "vietnnq-ptkill-$PART" "docker run --rm --name vietnnq-$P-$LV-kill-p$PART --cpuset-cpus $CPU --memory 2g -u $U \
  -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS= -e MULL_CFG=/w/scripts/mull_all.yml \
  -v $H/sir_build:/w -v $X/$P/source.alt/source.orig:/src:ro -v $X/$P/inputs:/inputs:ro \
  --entrypoint python3 dc_sqlite:latest /w/scripts/sir_pipeline.py kill /w/pairs/${P}_part$PART >> $LOG 2>&1; echo \"\$(date -Is) part $PART exit \$?\" >> $LOG"
