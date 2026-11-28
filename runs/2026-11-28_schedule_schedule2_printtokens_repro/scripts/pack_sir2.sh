#!/usr/bin/env bash
# Package one SIR program as the release did, with the code of fix/audit-22-11 @17054f6 (src_17054f6):
# sir_pack.py -> pack_release.py -> to_schema_v1.py (+ --check) -> tar.gz, every Python step in the evalpy image,
# HOME = the level folder (pack_release.py reads the sir_pack.py output and, since 6c9af72, the raw kill records).
# usage: pack_sir2.sh LV PROG   (L1: tcas totinfo replace, run with 9409244; L3: schedule schedule2 printtokens)
set -eu
LV=$1; P=$2
R=$HOME/IT5440/mteval_repro; H=$R/$LV; S=$R/src_17054f6/factory/release_v1; PK=$R/pkg/${LV}_17054f6/$P
U="$(id -u):$(id -g)"; X=()
case $P in   # input of sir_pack.py, and where pack_release.py reads its output (SUBJ[...]["src"])
  tcas)    IN=$H/sir_build/out/tcas_xie; SRC_OUT=$H/sir_build/release/tcas; X=("$IN/mutants_cxx_default.json") ;;
  totinfo) IN=$H/sir_build/pairs/totinfo_xie; SRC_OUT=$H/sir_build/release/totinfo ;;
  replace|schedule|schedule2|printtokens) IN=$H/sir_build/pairs/${P}_xie; SRC_OUT=$H/chi/mteval_release/${P}_build ;;
  *) echo "unknown $P"; exit 1 ;;
esac
rm -rf "$SRC_OUT" "$PK"; mkdir -p "$PK/final" "$(dirname "$SRC_OUT")"
dpy() { docker run --rm --network none -u "$U" -e HOME="$H" -v "$R:$R" -w "$S/release" --entrypoint python3 evalpy:latest "$@"; }
echo "== 1 sir_pack.py"; dpy "$S/sir/sir_pack.py" "$IN" "$SRC_OUT" "$P" ${X[@]+"${X[@]}"}
echo "== 2 pack_release.py"; dpy pack_release.py "$P" "$PK/preview"
echo "== 3 to_schema_v1.py"; dpy to_schema_v1.py "$PK/preview/mteval_${P}_v1" "$PK/final/mteval_${P}_v1"
echo "== 3b to_schema_v1.py --check"; dpy to_schema_v1.py --check "$PK/final/mteval_${P}_v1"
echo "== 4 tar"; tar -czf "$PK/final/mteval_${P}_v1.tar.gz" -C "$PK/final" "mteval_${P}_v1"
ls -la "$PK/final"
