#!/usr/bin/env python3
import sys
import time
from pathlib import Path

# Add factory dir
factory_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(factory_dir))

from build_empirical_siemens import build_empirical_subject

REPO_DIR = Path("/home/png/mteval")
REMAINING = ["schedule2", "totinfo", "print_tokens2"]

def main():
    print("=== STARTING EMPIRICAL REMAINING SIEMENS PIPELINE ===")
    t0 = time.time()
    for subj in REMAINING:
        print(f"\n[{time.strftime('%H:%M:%S')}] >>> PROCESSING {subj.upper()} <<<")
        try:
            build_empirical_subject(subj, REPO_DIR)
            print(f"[✓] {subj.upper()} FINISHED SUCCESSFULLY!")
        except Exception as e:
            print(f"[✗] {subj.upper()} FAILED with exception: {e}")
            import traceback
            traceback.print_exc()
    print(f"\n=== ALL REMAINING SIEMENS SUBJECTS COMPLETED IN {time.time() - t0:.1f}s ===")

if __name__ == "__main__":
    main()
