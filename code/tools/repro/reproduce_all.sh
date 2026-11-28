#!/bin/bash
# ==============================================================================
# MTEval Artifact Reproduction Master Script
# Reproduces quality audits, dataset integrity checks, and adequacy evaluations
# ==============================================================================
set -e
cd "$(dirname "${BASH_SOURCE[0]}")/../.."  # run from the repository root

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}======================================================================${NC}"
echo -e "${BLUE}   MTEval Benchmark: Automated Empirical Reproduction Suite          ${NC}"
echo -e "${BLUE}======================================================================${NC}"

# 1. Environment Check
echo -e "\n${YELLOW}[1/4] Checking Execution Environment...${NC}"
python3 --version
python3 -c "
import numpy as np
import scipy
print(f'  ✓ NumPy version: {np.__version__}')
print(f'  ✓ SciPy version: {scipy.__version__}')
"
echo -e "${GREEN}  [✓] Environment and dependencies validated successfully.${NC}"

# 2. Run Test Suite
echo -e "\n${YELLOW}[2/4] Running Framework Unit & Regression Tests...${NC}"
if command -v pytest &> /dev/null; then
    pytest tests/ -v
else
    python3 -m unittest discover tests -v
fi
echo -e "${GREEN}  [✓] All framework test cases passed.${NC}"

# 2b. Real-defect catalog: internal consistency + docs agreement (add --online to resolve upstream URLs)
echo -e "\n${YELLOW}[2b/4] Verifying the real-defect catalog...${NC}"
python3 tools/repro/verify_real_defects.py

# 3. Download & Audit Benchmark Subjects
echo -e "\n${YELLOW}[3/4] Checking and Auditing Benchmark Subjects (mteval dataset audit)...${NC}"
SUBJECTS=("grep" "schedule" "replace")

for subj in "${SUBJECTS[@]}"; do
    echo -e "\n--> Processing subject: ${BLUE}${subj}${NC}..."
    CACHE_DIR="$HOME/.cache/mteval/subjects/${subj}"
    if [ ! -d "$CACHE_DIR" ]; then
        echo "    Subject not found in cache. Downloading from Zenodo draft..."
        python3 -m mteval.cli dataset download "${subj}"
    else
        echo "    Subject found in cache."
    fi
    echo "    Running the dataset audit (errors fail the run; warnings are reported)..."
    python3 -m mteval.cli dataset audit "$CACHE_DIR"
done

# 4. Evaluate Adequacy Criteria
echo -e "\n${YELLOW}[4/4] Evaluating Adequacy Criteria (C_diff, D_dist)...${NC}"
python3 -c "
from mteval.core.subject import Subject
from pathlib import Path
import numpy as np

cache_dir = Path.home() / '.cache' / 'mteval' / 'subjects'
subjects = ['grep', 'schedule', 'replace']

print(f'\n{\"Subject\":<15} {\"Status\":<15} {\"C_diff (Coverage)\":<20} {\"D_dist (Diversity)\":<20}')
print('-' * 70)

for s in subjects:
    s_path = cache_dir / s
    if s_path.is_dir():
        subj = Subject(str(s_path))
        n_pairs = len(subj.pairs)
        sample_suite = np.arange(min(50, n_pairs))
        c_val = subj.evaluate_metric('C_diff', sample_suite)
        d_val = subj.evaluate_metric('D_dist', sample_suite)
        print(f'{s:<15} {\"loaded\":<15} {c_val*100:>8.2f}%            {d_val*100:>8.2f}%')
print('-' * 70)
"

echo -e "\n${GREEN}======================================================================${NC}"
echo -e "${GREEN} [✓] REPRODUCTION COMPLETE: AUDITS HAD NO ERRORS, METRICS EVALUATED     ${NC}"
echo -e "${GREEN}======================================================================${NC}"
