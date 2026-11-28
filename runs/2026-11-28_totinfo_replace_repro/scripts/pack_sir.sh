#!/usr/bin/env bash
# Package one SIR program as the release did: sir_pack.py -> pack_release.py -> to_schema_v1.py (+ --check) -> tar.gz,
# every Python step in the evalpy image, HOME = the level folder.  usage: pack_sir.sh L1 PROG   (PROG: totinfo | replace)
set -eu
LV=$1; P=$2
R=$HOME/IT5440/mteval_repro; H=$R/$LV; S=$R/src/factory/release_v1; PK=$R/pkg/$LV/$P; U="$(id -u):$(id -g)"
case $P in   # where pack_release.py reads the output of sir_pack.py (SUBJ[...]["src"] in pack_release.py)
  totinfo) SRC_OUT=$H/sir_build/release/totinfo ;;
  replace) SRC_OUT=$H/chi/mteval_release/replace_build ;;
  *) echo "unknown $P"; exit 1 ;;
esac
rm -rf "$SRC_OUT" "$PK"; mkdir -p "$PK/final" "$(dirname "$SRC_OUT")"
dpy() { docker run --rm --network none -u "$U" -e HOME="$H" -v "$R:$R" -w "$S/release" --entrypoint python3 evalpy:latest "$@"; }
echo "== 1 sir_pack.py"; dpy "$S/sir/sir_pack.py" "$H/sir_build/pairs/${P}_xie" "$SRC_OUT" "$P"
echo "== 2 pack_release.py"; dpy pack_release.py "$P" "$PK/preview"
echo "== 3 to_schema_v1.py"; dpy to_schema_v1.py "$PK/preview/mteval_${P}_v1" "$PK/final/mteval_${P}_v1"
echo "== 4 tar"; tar -czf "$PK/final/mteval_${P}_v1.tar.gz" -C "$PK/final" "mteval_${P}_v1"
ls -la "$PK/final"
