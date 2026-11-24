#!/usr/bin/env bash
# ==============================================================================
# MTEval Server Pipeline Runner
# Automates execution, ingestion, verification, and packaging for large-scale
# benchmark systems (SQLite, DuckDB, Z3, CVC4, TVM) on Linux compute servers.
# ==============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FACTORY_DIR="$(dirname "$SCRIPT_DIR")"
TOOLS_DIR="$(dirname "$FACTORY_DIR")"
REPO_DIR="$(dirname "$TOOLS_DIR")"

SUBJECT="${1:-sqlite}"
DATA_SRC="${2:-/app/data/$SUBJECT}"
UPLOAD_ZENODO="${UPLOAD_ZENODO:-false}"

echo "======================================================================"
echo "MTEVAL SERVER FACTORY PIPELINE: $SUBJECT"
echo "======================================================================"
echo "[*] Repo Root: $REPO_DIR"
echo "[*] Subject:   $SUBJECT"
echo "[*] Source:    $DATA_SRC"

# 1. Run environment check
echo -e "\n[Step 1/4] Running pre-flight diagnostic..."
python3 "$SCRIPT_DIR/check_env.py"

# 2. Ingest into canonical MTEval format
echo -e "\n[Step 2/4] Ingesting subject into MTEval standard format..."
OUT_SUBJECT_DIR="$REPO_DIR/mteval_dataset/subjects/$SUBJECT"

if [ "$SUBJECT" = "sqlite" ]; then
    # Use dedicated SQLite ingestion
    python3 "$FACTORY_DIR/ingest_sqlite.py" --src "$DATA_SRC" --out "$OUT_SUBJECT_DIR"
else
    echo "[!] Generic subject ingestion not yet implemented for '$SUBJECT'."
    echo "    Please create tools/build/ingest_${SUBJECT}.py or provide formatted kit."
    exit 1
fi

# 3. Package into atomic tarball
echo -e "\n[Step 3/4] Packaging atomic package $SUBJECT.tar.gz..."
python3 "$TOOLS_DIR/publish/package_subject.py" "$OUT_SUBJECT_DIR"

# 4. Optional Zenodo upload
if [ "$UPLOAD_ZENODO" = "true" ]; then
    echo -e "\n[Step 4/4] Uploading to Zenodo Deposit..."
    TARBALL="$REPO_DIR/dist/packages/$SUBJECT.tar.gz"
    if [ -f "$TARBALL" ]; then
        python3 "$TOOLS_DIR/publish/upload_dataset_to_zenodo.py" --file "$TARBALL"
    else
        echo "[-] Tarball $TARBALL not found for upload."
    fi
else
    echo -e "\n[Step 4/4] Zenodo upload skipped (Set UPLOAD_ZENODO=true to enable)."
fi

echo -e "\n[✓] Pipeline execution finished for $SUBJECT!"
echo "======================================================================"
