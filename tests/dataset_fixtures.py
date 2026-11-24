import json
import numpy as np


# ---------------------------------------------------------------------- reader
def write_dataset(path, n_line=10, extra_meta=None):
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
    np.savez(path / "elements.npz", **arrays)
    meta = {"n_pairs": 3, "n_line": n_line, "n_branch": 6, "n_func": 4}
    meta.update(extra_meta or {})
    (path / "elements_meta.json").write_text(json.dumps(meta))
    return path
