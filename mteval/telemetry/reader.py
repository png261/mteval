"""
Reading of binary compressed telemetry files (elements, outputs, distances, spectra).

Per-pair datasets store, for every pair p and execution side s in {a, b}, sparse arrays
``{p}_{s}_line``, ``{p}_{s}_hits`` (hit counts aligned with the line ids),
``{p}_{s}_branch`` and ``{p}_{s}_func`` (covered element ids). They are exposed as virtual
dense arrays of shape (N_pairs, 2, N_elements) via :class:`LazyCoverageArray`:

    telemetry["elements"]   binary line coverage (legacy key used by the original metrics)
    telemetry["lines"]      line hit counts
    telemetry["branches"]   branch coverage (0/1)
    telemetry["functions"]  function coverage (0/1)
    telemetry["line_counts"], telemetry["branch_counts"]
                            raw execution counts, when the package has ``{p}_{s}_line_count`` /
                            ``{p}_{s}_branch_count`` (aligned with ``_line`` / ``_branch``)
    telemetry["count_resolution"]  {"lines": "exact"|"log2"|"binary", "branches": "exact"|"binary"}

Note: .npz archives cannot be memory-mapped; arrays inside are read lazily, key by key.
"""

import warnings
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Union
import json
import numpy as np

from mteval.exceptions import TelemetryCorruptedError


class LazyCoverageArray:
    """
    Virtual 3D array of shape (N_pairs, 2, N_elements) dynamically backed by sparse
    per-pair index arrays in elements.npz. Avoids multi-gigabyte dense allocations.

    kind:        'line' | 'branch' | 'func' (suffix of the per-pair keys)
    with_counts: for 'line', fill hit counts from the aligned '*_hits' arrays instead of 1
    values:      suffix of aligned value arrays to fill instead ('line_count', 'branch_count': raw execution
                 counts, uint32, saturating); overrides with_counts
    """
    def __init__(self, npz_data: Any, n_pairs: int, n_elements: int,
                 kind: str = "line", with_counts: bool = False, values: Optional[str] = None):
        self._npz = npz_data
        self.n_pairs = int(n_pairs)
        self.n_elements = int(n_elements)
        self.kind = kind
        self.values = values
        self.with_counts = bool(with_counts) and kind == "line" and values is None
        self._dtype = np.uint32 if values else (np.uint16 if self.with_counts else np.uint8)
        self.shape = (self.n_pairs, 2, self.n_elements)
        self.ndim = 3
        self._warned = False

    def __len__(self) -> int:
        return self.n_pairs

    def _fill(self, out: np.ndarray, p_idx: int) -> None:
        """Write the two arms of pair p_idx into out[(2, n_elements)]."""
        for arm, side in enumerate("ab"):
            key = f"{p_idx}_{side}_{self.kind}"
            if key not in self._npz:
                continue
            ids = np.asarray(self._npz[key])
            valid = (ids >= 0) & (ids < self.n_elements)
            if not valid.all() and not self._warned:
                self._warned = True
                warnings.warn(
                    f"{key}: element ids outside [0, {self.n_elements}) were dropped; "
                    f"check n_{self.kind} in elements_meta.json", RuntimeWarning, stacklevel=4)
            values = np.ones(int(valid.sum()), dtype=self._dtype)
            hkey = f"{p_idx}_{side}_hits"
            ckey = f"{p_idx}_{side}_{self.values}"
            if self.values and ckey in self._npz:
                counts = np.asarray(self._npz[ckey])
                if counts.shape == ids.shape:
                    values = np.minimum(counts[valid], np.iinfo(np.uint32).max).astype(self._dtype)
            elif self.with_counts and hkey in self._npz:
                hits = np.asarray(self._npz[hkey])
                if hits.shape == ids.shape:
                    if hits.dtype == np.int8:  # counts 128..255 were stored wrapped
                        hits = hits.view(np.uint8)
                    values = np.maximum(hits[valid], 1).astype(self._dtype)
            out[arm, ids[valid]] = values

    def __getitem__(self, idx: Union[int, slice, list, np.ndarray]) -> np.ndarray:
        if isinstance(idx, (int, np.integer)):
            p_idx = int(idx)
            if p_idx < 0:
                p_idx += self.n_pairs
            if not 0 <= p_idx < self.n_pairs:
                raise IndexError(f"pair index {idx} out of range for {self.n_pairs} pairs")
            res = np.zeros((2, self.n_elements), dtype=self._dtype)
            self._fill(res, p_idx)
            return res

        if isinstance(idx, slice):
            indices = list(range(*idx.indices(self.n_pairs)))
        elif isinstance(idx, (list, np.ndarray)):
            indices = [int(i) for i in idx]
        else:
            raise IndexError(f"Unsupported indexing type: {type(idx)}")

        out = np.zeros((len(indices), 2, self.n_elements), dtype=self._dtype)
        for r_i, p_idx in enumerate(indices):
            if not 0 <= p_idx < self.n_pairs:
                raise IndexError(f"pair index {p_idx} out of range for {self.n_pairs} pairs")
            self._fill(out[r_i], p_idx)
        return out


class LazyElementsArray(LazyCoverageArray):
    """Binary line coverage (legacy 'elements' key): LazyCoverageArray(kind='line')."""
    def __init__(self, npz_data: Any, n_pairs: int, n_elements: int):
        super().__init__(npz_data, n_pairs, n_elements, kind="line", with_counts=False)


def _infer_n_elements(npz_data: Any, kind: str) -> int:
    top = -1
    suffixes = (f"_a_{kind}", f"_b_{kind}")
    for k in npz_data.files:
        if k.endswith(suffixes):
            arr = npz_data[k]
            if len(arr):
                top = max(top, int(arr.max()))
    return top + 1


def _load_array(path: Path, preferred: Sequence[str], what: str) -> np.ndarray:
    """Load one array from an .npz, choosing by name; never silently pick an arbitrary one."""
    try:
        with np.load(path) as data:
            for key in preferred:
                if key in data:
                    return data[key]
            files: List[str] = list(data.files)
            if len(files) == 1:
                return data[files[0]]
            if not files:
                raise TelemetryCorruptedError(f"{path} contains no arrays")
            warnings.warn(f"{path.name}: none of {list(preferred)} found among {files}; "
                          f"using '{files[0]}' as {what}", RuntimeWarning, stacklevel=3)
            return data[files[0]]
    except TelemetryCorruptedError:
        raise
    except Exception as e:
        raise TelemetryCorruptedError(f"Failed to decode {path}: {e}")


def load_telemetry(telemetry_dir: Path, mmap: bool = True) -> Dict[str, Any]:
    """
    Load all available .npz telemetry files from a subject's telemetry directory.
    (``mmap`` is accepted for backward compatibility and ignored: .npz archives cannot be
    memory-mapped; per-pair arrays are decompressed lazily on access.)
    """
    if not telemetry_dir.exists():
        return {}

    telemetry: Dict[str, Any] = {}

    # Load elements_meta.json or subject_meta.json if present
    elements_meta: Dict[str, Any] = {}
    for meta_name in ["elements_meta.json", "subject_meta.json"]:
        meta_file = telemetry_dir / meta_name
        if meta_file.exists():
            try:
                with open(meta_file, "r", encoding="utf-8") as f:
                    elements_meta.update(json.load(f))
            except Exception as e:
                warnings.warn(f"Ignoring unreadable {meta_file}: {e}", RuntimeWarning, stacklevel=2)

    # 1. Elements (execution coverage)
    elem_path = telemetry_dir / "elements.npz"
    if elem_path.exists():
        try:
            data = np.load(elem_path)
            if "elements" in data:  # dense format
                telemetry["elements"] = data["elements"]
                for key in ("lines", "branches", "functions"):
                    if key in data:
                        telemetry[key] = data[key]
                data.close()
            else:  # per-pair format: keep the archive open and read lazily
                n_pairs = elements_meta.get("n_pairs")
                if not n_pairs:
                    pids = set()
                    for k in data.files:
                        if "_" in k:
                            try:
                                pids.add(int(k.split("_")[0]))
                            except ValueError:
                                pass
                    n_pairs = max(pids) + 1 if pids else len(data.files)

                kinds = {k.split("_", 2)[2] for k in data.files if k.count("_") >= 2}

                def n_of(kind: str, *meta_keys: str) -> int:
                    for mk in meta_keys:
                        if elements_meta.get(mk):
                            return int(elements_meta[mk])
                    n = _infer_n_elements(data, kind)
                    warnings.warn(f"{elem_path.parent.name}: elements_meta.json has no "
                                  f"{'/'.join(meta_keys)}; inferred {n} {kind} elements from the data",
                                  RuntimeWarning, stacklevel=3)
                    return n

                n_line = n_of("line", "n_line", "n_covered_lines")
                telemetry["elements"] = LazyElementsArray(data, n_pairs=n_pairs, n_elements=n_line)
                telemetry["lines"] = LazyCoverageArray(data, n_pairs, n_line, "line", with_counts="hits" in kinds)
                if "branch" in kinds:
                    telemetry["branches"] = LazyCoverageArray(data, n_pairs, n_of("branch", "n_branch"), "branch")
                if "func" in kinds:
                    telemetry["functions"] = LazyCoverageArray(data, n_pairs, n_of("func", "n_func"), "func")
                # raw execution counts (packages >= add_counts.py); otherwise record how coarse the counts are
                if "line_count" in kinds:
                    telemetry["line_counts"] = LazyCoverageArray(data, n_pairs, n_line, "line", values="line_count")
                if "branch" in kinds and "branch_count" in kinds:
                    telemetry["branch_counts"] = LazyCoverageArray(data, n_pairs, n_of("branch", "n_branch"), "branch",
                                                                   values="branch_count")
                telemetry["count_resolution"] = {
                    "lines": "exact" if "line_count" in kinds else ("log2" if "hits" in kinds else "binary"),
                    "branches": "exact" if "branch_count" in kinds else "binary"}
        except TelemetryCorruptedError:
            raise
        except Exception as e:
            raise TelemetryCorruptedError(f"Failed to decode {elem_path}: {e}")

    # 2. Outputs (float64 tensors of y_src, y_fol)
    out_path = telemetry_dir / "outputs.npz"
    if out_path.exists():
        telemetry["outputs"] = _load_array(out_path, ["outputs"], "outputs")

    # 3. Distances (N x N pairwise matrix; D_dist uses the coverage-Jaccard matrix)
    dist_path = telemetry_dir / "distances.npz"
    if dist_path.exists():
        telemetry["distances"] = _load_array(dist_path, ["distances", "coverage_jaccard"], "distances")

    # 4. Spectra (SBFL fault localization spectrum)
    spec_path = telemetry_dir / "sbfl_spectra.npz"
    if spec_path.exists():
        telemetry["spectra"] = _load_array(spec_path, ["spectra", "realbug_spectra"], "spectra")

    return telemetry
