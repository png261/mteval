cd ~/sir_build
for p in tcas:tcas.c schedule:schedule.c schedule2:schedule2.c totinfo:tot_info.c printtokens:print_tokens.c printtokens2:print_tokens2.c replace:replace.c; do
  d=${p%%:*}; f=${p##*:}
  nice -n 19 taskset -c 13 python3 scripts/faultmatrix.py ~/sir_mirror/x/$d $f work/$d
done
