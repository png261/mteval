import json
import numpy as np


# ---------------------------------------------------------------------- reader
def write_dataset(path, n_line=10, extra_meta=None, counts=False):
    path.mkdir(parents=True, exist_ok=True)
    arrays = {
        "0_a_line": np.array([1, 2, 3], np.int32), "0_a_hits": np.array([5, 1, 2], np.int8),
        "0_b_line": np.array([2, 3, 4], np.int32), "0_b_hits": np.array([1, 1, 9], np.int8),
        "0_a_branch": np.array([0, 1], np.int32), "0_b_branch": np.array([1, 2], np.int32),
        "0_a_func": np.array([0], np.int32), "0_b_func": np.array([0, 1], np.int32),
    }
    for p in (1, 2):
        for s in "ab":
            arrays[f"{p}_{s}_line"] = np.array([p], np.int32)
            arrays[f"{p}_{s}_hits"] = np.array([1], np.int8)
            arrays[f"{p}_{s}_branch"] = np.array([p], np.int32)
            arrays[f"{p}_{s}_func"] = np.array([p], np.int32)
    if counts:  # raw execution counts aligned with _line / _branch (packages from add_counts.py)
        arrays.update({"0_a_line_count": np.array([40, 1, 6], np.uint32),
                       "0_b_line_count": np.array([1, 3, 700], np.uint32),
                       "0_a_branch_count": np.array([2, 5], np.uint32),
                       "0_b_branch_count": np.array([7, 1], np.uint32)})
        for p in (1, 2):
            for s in "ab":
                arrays[f"{p}_{s}_line_count"] = arrays[f"{p}_{s}_branch_count"] = np.array([3], np.uint32)
    np.savez(path / "elements.npz", **arrays)
    meta = {"n_pairs": 3, "n_line": n_line, "n_branch": 6, "n_func": 4}
    meta.update(extra_meta or {})
    (path / "elements_meta.json").write_text(json.dumps(meta))
    return path


# ------------------------------------------------------------- v1 package builder
import hashlib  # noqa: E402


def default_mutants():
    return [
        {"id": 0, "mid": 0, "status": "ok", "kills": [0, 1], "crashes": [], "reached": 1},
        {"id": 1, "mid": 1, "status": "ok", "kills": [2], "crashes": [2], "reached": 1},
        {"id": 2, "mid": 2, "status": "ok", "kills": [], "crashes": [], "reached": 0},
    ]


def make_package(root, mutants=None, pairs=None, clean=None, meta_extra=None, hashes=True):
    """A minimal valid v1-style package (3 pairs) built on the telemetry fixture."""
    write_dataset(root)
    pairs = pairs or [{"id": i, "mr": "m1" if i < 2 else "m2", "a": [i, 1], "b": [i, 2]} for i in range(3)]
    meta = {"subject": "toy", "pairs": len(pairs), "toolchain": "gcc + Mull (test)",
            "ground_truth": {"mutants": len(mutants or default_mutants()), "restricted_to_valid_pairs": True}}
    meta.update(meta_extra or {})
    (root / "subject_meta.json").write_text(json.dumps(meta))
    (root / "pairs.json").write_text(json.dumps(pairs))
    (root / "clean.json").write_text(json.dumps(clean or {str(i): {"status": "pass"} for i in range(len(pairs))}))
    (root / "mutants_all.json").write_text(json.dumps(mutants if mutants is not None else default_mutants()))
    if hashes:
        write_manifest(root)
    return root


def write_manifest(root):
    lines = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.name != "MANIFEST.sha256":
            lines.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root)}")
    (root / "MANIFEST.sha256").write_text("\n".join(lines) + "\n")
