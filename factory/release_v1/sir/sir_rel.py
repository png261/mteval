"""Output relations of the Xie et al. (IST 2013, Sec. 4.1.3) MRs for the SIR Siemens programs. check() -> True if the
relation holds between the source output oa and the follow-up output ob (both str)."""
import collections, re

TOT = re.compile(r"2info\s*=\s*(-?[\d.]+)\s+df\s*=\s*(\d+)")


def _pt_lines(o):
    return [l for l in o.split("\n") if l.strip()]


def _pt_cat(l):
    return l.split(",", 1)[0] if "," in l else l


def _ti_tables(o):  # per-table result lines (info line or message), in input order; comments/blank/total dropped
    return [l for l in o.split("\n") if l.strip() and not l.startswith("#") and not l.startswith("total")
            and not l.startswith("***")]


def _ti_total(o):
    for l in o.split("\n"):
        if l.startswith("total"):
            m = TOT.search(l)
            return (float(m.group(1)), int(m.group(2))) if m else None
    return None


def _close(x, y, tol):
    return abs(x - y) <= tol


def _counts(o):  # grep -c output -> int, None if it is not one number
    try:
        return int(o.strip())
    except ValueError:
        return None


def _lines(o):
    ls = o.split("\n")
    return ls[:-1] if ls and ls[-1] == "" else ls


def check(rel, info, oa, ob):
    if oa is None or ob is None:
        return False
    if rel == "eq":
        return oa == ob
    if rel == "sub":  # grep, Ren et al. IST 2026 MRs: the lines of one side are a sub-multiset of the other's
        x, y = (oa, ob) if info["d"] == "ab" else (ob, oa)  # x must be included in y
        if info.get("c"):  # -c: compare the counts
            cx, cy = _counts(x), _counts(y)
            return cx is not None and cy is not None and cx <= cy
        cx, cy = collections.Counter(_lines(x)), collections.Counter(_lines(y))
        return all(cy[k] >= v for k, v in cx.items())
    if rel == "count_eq":  # schedule2 (and schedule MR3): only the number of printed jobs
        return len(oa.split()) == len(ob.split())
    if rel == "pt_upper":  # same number of tokens; keyword -> identifier; other categories unchanged
        la, lb = _pt_lines(oa), _pt_lines(ob)
        if len(la) != len(lb):
            return False
        for x, y in zip(la, lb):
            cx, cy = _pt_cat(x), _pt_cat(y)
            if cx == "keyword":
                if cy != "identifier":
                    return False
            elif cx != cy:
                return False
        return True
    if rel == "pt_subset":  # O_f is a sub-multiset of O_s
        ca, cb = collections.Counter(_pt_lines(oa)), collections.Counter(_pt_lines(ob))
        return all(ca[k] >= v for k, v in cb.items())
    if rel == "ti_total2":  # whole file duplicated: total 2info and total df double
        ta, tb = _ti_total(oa), _ti_total(ob)
        if ta is None or tb is None:
            return False
        return _close(tb[0], 2 * ta[0], 0.02 + 1e-6 * ta[0]) and tb[1] == 2 * ta[1]
    if rel in ("ti_dup", "ti_scale"):
        A, B = _ti_tables(oa), _ti_tables(ob)
        t = info["t"]
        if len(A) <= t or len(B) <= t:
            return False
        ma, mb = TOT.search(A[t]), TOT.search(B[t])
        if not ma or not mb:
            return False
        ia, da, ib, db = float(ma.group(1)), int(ma.group(2)), float(mb.group(1)), int(mb.group(2))
        if rel == "ti_dup":
            return _close(ib, 2 * ia, 0.02 + 1e-6 * ia) and db == da + info["r"] * (info["c"] - 1)
        k = info["k"]
        return _close(ib, k * ia, 0.01 * k + 0.01 + 1e-6 * ia) and db == da
    raise ValueError(rel)
