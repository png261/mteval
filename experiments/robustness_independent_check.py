# Independent re-check of the robustness result. Does not import the project's script.
# For each package and MR: published suites (D1) and N resampled suites of the median published size,
# drawn with seeds that differ from the project's (seed index s). Ground truths: all killed mutants,
# distinct kill sets, minimal (subsuming) kill sets, and a random control of the same size as minimal.
# Output: per (seed, scope, gt) the mean of tau(mc_line) - tau(line) over MR cells, with a bootstrap CI.
import json, sys, os, math
import numpy as np
from collections import defaultdict

SIR = {"tcas", "totinfo", "replace", "schedule", "schedule2", "printtokens", "printtokens2", "grep"}
N = 200


def tau_b(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    sx = np.sign(x[:, None] - x[None, :]); sy = np.sign(y[:, None] - y[None, :])
    iu = np.triu_indices(len(x), 1); sx, sy = sx[iu], sy[iu]
    t = len(sx); tx = (sx == 0).sum(); ty = (sy == 0).sum()
    if tx == t or ty == t:
        return None
    return float((sx * sy).sum() / math.sqrt((t - tx) * (t - ty)))


def load(path):
    L = lambda f: json.load(open(os.path.join(path, f)))  # noqa: E731
    valid = sorted(int(k) for k, v in L("clean.json").items() if v.get("status") == "pass")
    pos = {p: i for i, p in enumerate(valid)}
    pop = L("population.json").get("run_set", {})
    ms = L("mutants_all.json"); ms = ms if isinstance(ms, list) else ms["mutants"]
    run = set(pop["mids"]) if isinstance(pop, dict) and "mids" in pop else {m["mid"] for m in ms}
    ks = [frozenset(pos[p] for p in (m.get("kills") or []) if p in pos) for m in ms if m["mid"] in run]
    ks = [k for k in ks if k]
    uniq = list(set(ks))
    mini = [k for k in uniq if not any(o < k for o in uniq)]
    em = L("elements_meta.json"); nl = em["n_line"]
    z = np.load(os.path.join(path, "elements.npz")); names = set(z.files)
    A = np.zeros((len(valid), nl), bool); B = np.zeros((len(valid), nl), bool)
    for i, p in enumerate(valid):
        if f"{p}_a_line" in names: A[i, z[f"{p}_a_line"]] = True
        if f"{p}_b_line" in names: B[i, z[f"{p}_b_line"]] = True
    def killmat(M):
        K = np.zeros((len(M), len(valid)), bool)
        for r, k in enumerate(M): K[r, list(k)] = True
        return K
    pub = defaultdict(lambda: defaultdict(list)); pool = defaultdict(list)
    for p in L("pairs.json"):
        if p["id"] in pos:
            pool[p["mr"]].append(pos[p["id"]])
            if p.get("suite", 0): pub[p["mr"]][p["suite"]].append(pos[p["id"]])
    return dict(name=os.path.basename(path.rstrip("/"))[7:-3], A=A, B=B, U=A | B, X=A ^ B,
                K={"all": killmat(ks), "distinct": killmat(uniq), "minimal": killmat(mini)},
                n={"all": len(ks), "distinct": len(uniq), "minimal": len(mini)}, pub=pub, pool=pool)


def cell_diffs(pk, suites, rnd_sets):
    line = [int(pk["U"][s].any(0).sum()) for s in suites]
    mc = [int(pk["X"][s].any(0).sum()) for s in suites]
    out = {}
    for g in ("all", "distinct", "minimal"):
        K = pk["K"][g]
        y = [int(K[:, s].any(1).sum()) for s in suites]
        a, b = tau_b(mc, y), tau_b(line, y)
        out[g] = None if a is None or b is None else a - b
    # random control: same number of killed mutants as the minimal set, averaged over draws
    ds = []
    for r in rnd_sets:
        K = pk["K"]["all"][r]
        y = [int(K[:, s].any(1).sum()) for s in suites]
        a, b = tau_b(mc, y), tau_b(line, y)
        if a is not None and b is not None: ds.append(a - b)
    out["random"] = float(np.mean(ds)) if ds else None
    return out


def ci(v, seed):
    v = np.asarray(v, float); rng = np.random.default_rng(seed)
    bs = rng.choice(v, size=(5000, len(v)), replace=True).mean(1)
    return float(v.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main():
    seeds = [int(s) for s in os.environ.get("SEEDS", "101,202,303,404,505").split(",")]
    pks = [load(p) for p in sys.argv[1:]]
    for pk in pks:
        print(f"{pk['name']:13s} killed {pk['n']['all']:4d} distinct {pk['n']['distinct']:4d} minimal {pk['n']['minimal']:3d}", flush=True)
    res = defaultdict(list)  # (design, seed, scope, gt) -> diffs
    for pk in pks:
        rr = np.random.default_rng(7)
        rnd = [rr.choice(pk["n"]["all"], size=pk["n"]["minimal"], replace=False) for _ in range(30)]
        scopes = ["11"] + (["sir+grep"] if pk["name"] in SIR else [])
        for mr, d in pk["pub"].items():
            designs = [("D1", None, [np.array(v) for v in d.values()])]
            size = int(np.median([len(v) for v in d.values()]))
            for s in seeds:
                rng = np.random.default_rng([s, sum(map(ord, pk["name"] + str(mr)))])
                pl = np.array(pk["pool"][mr]); sz = min(size, len(pl))
                designs.append(("D2", s, [rng.choice(pl, size=sz, replace=False) for _ in range(N)]))
            for des, s, suites in designs:
                cd = cell_diffs(pk, suites, rnd)
                if cd["minimal"] is not None and cd["random"] is not None:
                    cd["minimal-random"] = cd["minimal"] - cd["random"]
                for g, v in cd.items():
                    if v is None: continue
                    for sc in scopes: res[(des, s, sc, g)].append(v)
        print("done", pk["name"], flush=True)
    rows = []
    for (des, s, sc, g), v in sorted(res.items(), key=lambda kv: (kv[0][0], kv[0][1] or 0, kv[0][2], kv[0][3])):
        m, lo, hi = ci(v, 1)
        rows.append(dict(design=des, seed=s, scope=sc, gt=g, cells=len(v), mean=m, lo=lo, hi=hi))
        print(f"{des} seed={s} {sc:9s} {g:9s} n={len(v):3d} {m:+.3f} [{lo:+.3f}; {hi:+.3f}]")
    json.dump(rows, open(os.environ.get("OUT", "independent2.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
