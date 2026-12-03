# population of cvc4 incl. mutants in libcvc4.so (mull-runner --ld-search-path); same parse/output as mull_km.py list
import os, sqlite3, subprocess, sys, tempfile
sys.path.insert(0, os.path.expanduser("/home/nguyendinhquy/mc-validity/common/code/mull")); os.environ["SUBJ"] = "cvc4"
import mull_km as K
out = sys.argv[1]
with tempfile.TemporaryDirectory() as d:
    prog = os.path.join(d, "noop.sh"); open(prog, "w").write("#!/bin/sh\nexit 0\n"); os.chmod(prog, 0o755)
    subprocess.run(["/usr/bin/mull-runner-15", K.CONF["bin"], "--ld-search-path", "/app/cvc4_mull/build/src", "--dry-run",
                    f"--test-program={prog}", "--reporters", "SQLite", "--report-dir", d, "--report-name", "population"], check=True, capture_output=True)
    ids = [r[0] for r in sqlite3.connect(os.path.join(d, "population.sqlite")).execute("select mutant_id from mutant")]
ms = K.parse_mutant_ids(ids)
assert len(ms) == len(set(ids)), (len(ms), len(set(ids)))
K.jdump(ms, os.path.join(out, "mutants_all.json")); print("mutants", len(ms))
