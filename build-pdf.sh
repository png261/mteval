#!/usr/bin/env bash
# Build every PDF locally with tectonic (replaces the GitHub Actions workflow paper.yml, removed 17/12/2026).
#   ./build-pdf.sh                 all paper formats, the report and the slides
#   ./build-pdf.sh paper/ieee/vi   one or more folders that hold a main.tex
# Each folder gets its main.pdf next to main.tex; paper/ieee/vi also gets main-final.pdf (notes hidden, for the page count).
# tectonic uses XeTeX; arXiv builds with pdfLaTeX, so check an arXiv upload with `make pdf` in paper/ieee/vi as well.
set -euo pipefail
cd "$(dirname "$0")"
command -v tectonic >/dev/null || { echo "tectonic not found: brew install tectonic" >&2; exit 1; }

targets=("$@")
if [ ${#targets[@]} -eq 0 ]; then
  targets=(paper/ieee/vi paper/ieee/en paper/acm/en paper/lncs/en paper/elsevier/en paper/arxiv/en report/vi report/en presentations/final_report)
fi

pages() { command -v pdfinfo >/dev/null && pdfinfo "$1" | awk '/^Pages/ {print $2 " pages"}' || true; }

failed=0
for d in "${targets[@]}"; do
  if (cd "$d" && tectonic -X compile main.tex >/dev/null 2>build.log); then
    rm -f "$d/build.log"
    echo "ok   $d/main.pdf  $(pages "$d/main.pdf")"
  else
    echo "FAIL $d (see $d/build.log)"; failed=1
  fi
  if [ "$d" = paper/ieee/vi ] && [ -f "$d/main.pdf" ]; then
    sed 's/^\\shownotestrue/\\shownotesfalse/' "$d/main.tex" > "$d/main-final.tex"
    if (cd "$d" && tectonic -X compile main-final.tex >/dev/null 2>&1); then
      echo "ok   $d/main-final.pdf  $(pages "$d/main-final.pdf")"
    else
      echo "FAIL $d/main-final.tex"; failed=1
    fi
    rm -f "$d/main-final.tex"
  fi
  # the final deck is submitted as presentations/final_report.pdf
  if [ "$d" = presentations/final_report ] && [ -f "$d/main.pdf" ]; then
    cp "$d/main.pdf" presentations/final_report.pdf && echo "copy $d/main.pdf -> presentations/final_report.pdf"
  fi
done
exit $failed
