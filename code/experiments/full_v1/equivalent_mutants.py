#!/usr/bin/env python3
"""Find equivalent mutants with Trivial Compiler Equivalence (Papadakis et al., ICSE 2015), per function.

Mull puts every mutant of a source file into one module, as a copy of the mutated function. The copies and the unmutated
original (mull_<f>_original) are optimised with `opt -O2`; a mutant whose code equals the original code is equivalent.
The converse does not hold: a mutant that differs may still be equivalent, so the result is a lower bound.

Runs inside the Docker image of the system (clang-15, Mull 0.34.2).
usage: equivalent_mutants.py COMMANDS OUT.json WORKDIR WORKERS [MUTANTS.json]
COMMANDS      one "directory<TAB>compile command<TAB>Mull configuration" per line
MUTANTS.json  optional list of ids (default: every mutant)"""
import collections, json, os, re, shlex, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

ID = r"cxx_\w+:[^\"]+?:\d+:\d+:\d+:\d+"
MUT = re.compile(r'@"(%s(?:\.\d+)?)"' % ID)
LOC = re.compile(r'%("(?:[^"\\]|\\.)*"|[\w.$-]+)')
TYP = re.compile(r'^"?(struct|union|class|enum)\.')


def base(name):
    return re.match(ID, name).group(0)


def functions(path):
    name, body = None, []
    with open(path, errors="replace") as f:
        for l in f:
            if name is None:
                if l.startswith("define "):
                    name, body = re.search(r'@("(?:[^"\\]|\\.)*"|[\w.$-]+)\(', l).group(1).strip('"'), [l]
            elif l.startswith("}"):
                yield name, body
                name = None
            else:
                body.append(l)


def canon(body):
    """Function text without its name, inferred attributes and metadata; local names numbered by first use."""
    ids, lines = {}, []

    def ren(m):
        n = m.group(1).strip('"')
        return m.group(0) if TYP.match(n) else "%" + str(ids.setdefault(n, len(ids)))
    for i, l in enumerate(body):
        l = l.rstrip()
        if i == 0:  # the copies have the same signature; linkage and inferred attributes may differ
            l = " ".join("%" + x for x in re.findall(r"%(\d+)\b", l))
        l = re.sub(r"\s*; preds =.*", "", l)
        l = re.sub(r"\s#\d+\b", "", re.sub(r",? ![\w.]+ ![\w.]+(\(\))?", "", l))
        label = re.match(r'^("(?:[^"\\]|\\.)*"|[\w.$-]+):', l)
        lines.append(LOC.sub(ren, "%" + l if label else l))
    return "\n".join(x for x in lines if x.strip())


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", **kw)
    if r.returncode:
        raise RuntimeError(f"{cmd[0]} {r.returncode}: " + r.stderr[-400:])
    return r.stdout


def extract(bc, names, out):
    open(out + ".rsp", "w").write("\n".join("'-func=%s'" % n for n in names))
    sh(["llvm-extract-15", "@" + out + ".rsp", bc, "-S", "-o", out])


def compile_tu(i, line):
    """-> (bitcode, {original: [mutant copies]})"""
    d, cmd, cfg = line.split("\t")
    a, t, skip = [], f"{W}/tu{i}", False
    for x in shlex.split(cmd):
        if skip or x in ("-o", "-MF", "-MT"):
            skip = not skip
        elif not re.match(r"-O\d$|-MD$|-c$|-S$", x):
            a.append(x)
    sh([*a, "-O0", "-Xclang", "-disable-O0-optnone", "-w", "-Wno-error=return-type", "-c", "-emit-llvm", "-o", t + ".g.bc"],
       cwd=d, env=dict(os.environ, MULL_CONFIG=cfg))
    sh(["opt-15", "-strip-debug", "-enable-new-pm=0", t + ".g.bc", "-o", t + ".bc"])
    os.remove(t + ".g.bc")
    out = sh(["llvm-nm-15", "--defined-only", t + ".bc"])
    f = re.findall(r"\b(mull_\S+_original)$", out, re.M)
    if not f:
        os.remove(t + ".bc")
        return None, {}
    extract(t + ".bc", [x[5:-9] for x in f], t + ".tr.ll")
    g = {}
    for _, body in functions(t + ".tr.ll"):
        refs = [l for l in body if "store ptr @" in l]
        o = [m.group(1) for l in refs if (m := re.search(r'store ptr @"?(mull_[^\s"]+_original)"?,', l))]
        if o:
            m = [x for l in refs for x in MUT.findall(l) if WANT is None or base(x) in WANT]
            if m:
                g[o[0]] = sorted(set(m))
    os.remove(t + ".tr.ll")
    if not g:
        os.remove(t + ".bc")
        return None, {}
    return t + ".bc", g


def compare(job):
    n, bc, o, muts = job
    t = f"{W}/b{n}.ll"
    extract(bc, [o, *muts], t)
    s = open(t, errors="replace").read()
    open(t, "w").write(re.sub(r"^attributes #.*$", lambda m: re.sub(r"\b(optnone|noinline) ", "", m.group(0)), s, flags=re.M))
    sh(["opt-15", "-passes=default<O2>", "-S", t, "-o", t + ".o"])
    c = {k: canon(b) for k, b in functions(t + ".o")}
    for x in (t, t + ".o", t + ".rsp"):
        os.remove(x)
    return {m: c[m] == c[o] for m in muts}


if __name__ == "__main__":
    cmds, OUT, W, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    WANT = set(json.load(open(sys.argv[5]))) if len(sys.argv) > 5 else None
    os.makedirs(W, exist_ok=True)
    t0, res, jobs, bad = time.time(), collections.defaultdict(list), [], []
    L = [l.rstrip("\n") for l in open(cmds) if l.strip()]

    def safe(f, *a):
        try:
            return f(*a)
        except Exception as e:
            bad.append(f"{f.__name__} {str(a)[:150]}: {e}")
    def log(*a):
        print(f"{time.time() - t0:.0f}s", *a, flush=True)

    def one(i):
        """One translation unit from start to end, so that its bitcode can be deleted."""
        r = safe(compile_tu, i, L[i])
        if not r or not r[0]:
            return
        bc, g = r
        js = [(f"{i}_{a}_{j}", bc, o, m[j:j + B]) for a, (o, m) in enumerate(g.items()) for B in [40 if len(m) < 400 else 10]
              for j in range(0, len(m), B)]
        for v in (ex2 if len(L) < 40 else SEQ).map(lambda x: safe(compare, x), js):
            for k, eq in (v or {}).items():
                res[base(k)].append(eq)
        os.remove(bc)
        log("unit", i + 1, "of", len(L), "mutants", len(res), "equivalent", sum(all(v) for v in res.values()), "errors", len(bad))

    class SEQ:
        map = staticmethod(map)
    with ThreadPoolExecutor(N) as ex1, ThreadPoolExecutor(N) as ex2:
        list(ex1.map(one, range(len(L))))
    out = {k: all(v) for k, v in sorted(res.items())}
    json.dump({"mutants": out, "errors": bad, "not_found": sorted(WANT - set(out)) if WANT else []}, open(OUT, "w"), indent=0)
    log("DONE mutants", len(out), "equivalent", sum(out.values()), "errors", len(bad), "not found", len(WANT - set(out)) if WANT else 0)
    print("\n".join(bad[:5]))
