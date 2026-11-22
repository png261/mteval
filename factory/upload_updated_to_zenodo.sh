#!/bin/bash
set -e

TOKEN="FZytxR3fQi5ufD1VZmt77BRhUM7tIJdz86TQoNSpDv63CGox0VCs58ZBQk89"
BUCKET="https://zenodo.org/api/files/3a67ab95-fcb7-4c7e-917c-3e96767a673f"
DIST="/home/png/mteval/dist/packages"

PACKAGES=(
    "grep.tar.gz"
    "replace.tar.gz"
    "schedule2.tar.gz"
    "tcas.tar.gz"
    "totinfo.tar.gz"
    "print_tokens2.tar.gz"
    "tvm.tar.gz"
    "cvc4.tar.gz"
    "duckdb.tar.gz"
    "z3.tar.gz"
    "sqlite.tar.gz"
)

for pkg in "${PACKAGES[@]}"; do
    FILE="$DIST/$pkg"
    SIZE=$(du -h "$FILE" | cut -f1)
    echo "[*] Uploading $pkg ($SIZE)..."
    RES=$(curl -s -S --upload-file "$FILE" "$BUCKET/$pkg" -H "Authorization: Bearer $TOKEN")
    echo "    Response: $(echo "$RES" | head -c 120)..."
    echo "[✓] $pkg uploaded successfully!"
done

echo ""
echo "================================================="
echo "ALL PACKAGES UPLOADED SUCCESSFULLY TO ZENODO!"
echo "================================================="
