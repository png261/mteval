#!/usr/bin/env python3
"""Write the compile commands that equivalent_mutants.py needs, one file per system in ./cmd.

Run on the build server: needs ~/sir_build (builds of the SIR programs and grep) and the images dc_sqlite, dc_duckdb, dc_z3.
The flags are those of the Mull builds of the data packages. Mull needs -grecord-command-line where the package build had
it: without it, mutants in macros and in most DuckDB files are dropped."""
import os, re, subprocess

os.makedirs("cmd", exist_ok=True)
P = "-fpass-plugin=/usr/lib/mull-ir-frontend-15 -g -grecord-command-line -std=gnu89 -I."
for s in "totinfo replace schedule schedule2 printtokens printtokens2 grep tcas".split():
    d = f"/w/{'out' if s == 'tcas' else 'pairs'}/{s}_xie/build/mull"
    c = [x for x in os.listdir(os.path.expanduser("~/sir_build") + d[2:]) if x.endswith(".c")]
    assert len(c) == 1
    x = {"replace": "-D_POSIX_C_SOURCE=200112L", "grep": "-DHAVE_CONFIG_H"}.get(s, "")
    open(f"cmd/{s}.txt", "w").write(f"{d}\tclang-15 {P} {x} {c[0]}\t/w/scripts/mull_all.yml\n")


def out(img, c):
    return subprocess.run(["docker", "run", "--rm", "--entrypoint", "bash", img, "-c", c], capture_output=True, text=True).stdout


def write(name, d, cmds, cfg="/app/mull.yml"):
    open(f"cmd/{name}.txt", "w").write("".join(f"{d}\t{l}\t{cfg}\n" for l in cmds))


d = "/app/duckdb_mull/build/release"
write("duckdb", d, [l for l in out("dc_duckdb", f"cd {d}; ninja -t commands duckdb").splitlines() if " -c " in l])
d = "/app/z3_mull/build"
write("z3", d, [l for l in out("dc_z3", f"cd {d}; make -n -B z3 2>/dev/null").splitlines() if l.startswith("clang") and ".cpp" in l])

# SQLite: sqlite3.c once per mutation operator, so that each module stays small; shell.c in one go
d, mk = "/app/sqlite_mull", lambda t: out("dc_sqlite", f"cd {d}; make -n -B {t} 2>/dev/null").replace("\\\n", " ").splitlines()
c = [l for l in mk("sqlite3.lo") if l.strip().endswith("-c sqlite3.c")][0]
open("cmd/sqlite.txt", "w").close()
OPS = """eq_to_ne ne_to_eq lt_to_le lt_to_ge post_inc_to_post_dec add_to_sub gt_to_ge gt_to_le sub_to_add ge_to_lt ge_to_gt mul_to_div
le_to_lt le_to_gt div_to_mul pre_inc_to_pre_dec rem_to_div minus_to_noop""".split()
for o in OPS:
    open(f"cmd/mull_{o}.yml", "w").write(f"mutators:\n - cxx_{o}\nexcludePaths:\n - gtest\n - gmock\n - test\ntimeout: 600000\nquiet: true\n")
    open("cmd/sqlite.txt", "a").write(f"{d}\t{c[c.index('clang-15'):]}\t/s/cmd/mull_{o}.yml\n")
c = [l for l in mk("sqlite3") if "shell.c sqlite3.c" in l][-1]
c = re.sub(r" -o \S+| -rpath \S+| sqlite3\.c| \S+\.(?:la|lo|o|a)\b| /usr/lib\S*| -(?:l|Wl|L|R)\S*", "", c[c.index("clang-15"):])
write("sqlite_shell", d, [c])
