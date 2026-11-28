#!/usr/bin/env bash
# After one finished L3 / L3b pipeline: package it (pack_sir2.sh), level-A check of the new tarball (check_package.py of
# src_17054f6), compare it with the Zenodo package (compare_packages.py, kill_diff.py, cell_agreement.py, meta_diff.py),
# `mteval dataset audit` of both packages (venv of src @9409244, as for tcas, tot_info, replace), numbers (summarize_sir3.py).
# Every step runs in a container without network.
# usage: post_sir3.sh LV PROG [TAG]   (TAG: suffix of the result files; schedule2 of L3b: _r100)
set -eu
LV=$1; P=$2; TAG=${3:-}
R=$HOME/IT5440/mteval_repro; S=$R/src_17054f6/factory/release_v1; U="$(id -u):$(id -g)"; L=$R/logs; N=$R/notes
PK=$R/pkg/${LV}_17054f6/$P; NEW=$PK/final/mteval_${P}_v1; REF=$R/ref/checkA_$P/mteval_${P}_v1; RAW=$R/$LV/sir_build/pairs/${P}_xie
dpy() { docker run --rm --name "vietnnq-$P-$LV-post" --network none -u "$U" -v "$R:$R" -w "$R" --entrypoint python3 evalpy:latest -I "$@"; }
aud() { docker run --rm --name "vietnnq-$P-$LV-audit" --network none -u "$U" -e HOME="$R/venv_cache" -v "$R:$R" --entrypoint bash \
  python:3.12-slim -c "$R/venv_cache/venv/bin/mteval dataset audit $1 --json $2" > "${2%.json}.txt" 2>&1; }
echo "== pack";  bash "$N/pack_sir2.sh" "$LV" "$P" > "$L/${LV}_17054f6_${P}_pack.log" 2>&1
echo "== check_package (level A)"; rm -rf "$PK/checkA"; dpy "$S/release/check_package.py" "$NEW.tar.gz" "$PK/checkA" > "$L/checkA_${P}${TAG}_new.txt" 2>&1
echo "== compare"; dpy "$N/compare_packages.py" "$REF" "$NEW" "$L/cmp_ref_vs_${P}${TAG}.json" > "$L/cmp_ref_vs_${P}${TAG}.txt" 2>&1
dpy "$N/kill_diff.py" "$REF" "$NEW" "$RAW" > "$L/kill_diff_${P}${TAG}.json"
dpy "$N/cell_agreement.py" "$RAW" "$REF" > "$L/cell_agreement_${P}${TAG}.json"
dpy "$N/meta_diff.py" "$REF" "$NEW" "$L/meta_diff_ref_vs_${P}${TAG}.json"
echo "== audit"; [ -s "$L/mteval_audit_${P}_ref.json" ] || aud "$REF" "$L/mteval_audit_${P}_ref.json"
aud "$NEW" "$L/mteval_audit_${P}${TAG}_new.json"
echo "== summary"; dpy "$N/summarize_sir3.py" "$R" "$LV" "$P" $TAG > /dev/null
echo "POST DONE $LV $P$TAG"
