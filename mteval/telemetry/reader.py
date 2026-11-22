"""
Fast reading of binary compressed telemetry files (elements, outputs, distances, spectra).
Supports both monolithic 3D matrices and streaming per-pair arrays via LazyElementsArray.
"""

from pathlib import Path
from typing import Dict, Any, Union
import json
import numpy as np

from mteval.exceptions import TelemetryCorruptedError

class LazyElementsArray:
    """
    Virtual 3D array of shape (N_pairs, 2, N_elements) dynamically backed by
    sparse per-pair index arrays in elements.npz (keys ``<pid>_<side>_<kind>``).

    kind = "line" | "branch" | "func". For lines, if ``<pid>_<side>_hits`` exists (mc-validity kits store
    floor(log2(hit count)) per covered line), the cell holds ``bucket + 1`` so that ``> 0`` still means
    "covered" and ``src != fol`` compares hit-count buckets (as mc_hit in the original study). Otherwise cells are 0/1.
    Previously only ``*_line`` was read, as 0/1, so hit counts, branches and functions were silently ignored.
    """
    def __init__(self, npz_data: Any, n_pairs: int, n_elements: int, kind: str = "line", use_hits: bool = True):
        self._npz = npz_data
        self._files = set(npz_data.files) if hasattr(npz_data, "files") else set(npz_data)
        self.kind = kind
        self.use_hits = use_hits and kind == "line"
        self.n_pairs = int(n_pairs)
        self.n_elements = int(n_elements)
        self.shape = (self.n_pairs, 2, self.n_elements)
        self.ndim = 3

    def __len__(self) -> int:
        return self.n_pairs

    def _fill(self, row: np.ndarray, p_idx: int) -> None:
        for s_i, side in enumerate("ab"):
            key = f"{p_idx}_{side}_{self.kind}"
            if key not in self._files:
                continue
            idx = np.asarray(self._npz[key])
            hkey = f"{p_idx}_{side}_hits"
            if self.use_hits and hkey in self._files:
                vals = np.asarray(self._npz[hkey]).astype(np.int16) + 1
                if len(vals) != len(idx):
                    raise TelemetryCorruptedError(f"{hkey} has {len(vals)} entries but {key} has {len(idx)}")
            else:
                vals = np.ones(len(idx), dtype=np.int16)
            ok = (idx >= 0) & (idx < self.n_elements)
            row[s_i, idx[ok]] = vals[ok]

    def __getitem__(self, idx: Union[int, slice, list, np.ndarray]) -> np.ndarray:
        if isinstance(idx, (int, np.integer)):
            res = np.zeros((2, self.n_elements), dtype=np.int16)
            self._fill(res, int(idx))
            return res

        if isinstance(idx, slice):
            indices = list(range(*idx.indices(self.n_pairs)))
        elif isinstance(idx, (list, np.ndarray)):
            indices = [int(i) for i in idx]
        else:
            raise IndexError(f"Unsupported indexing type: {type(idx)}")

        out = np.zeros((len(indices), 2, self.n_elements), dtype=np.int16)
        for r_i, p_idx in enumerate(indices):
            self._fill(out[r_i], p_idx)
        return out


def load_telemetry(telemetry_dir: Path, mmap: bool = True) -> Dict[str, Any]:
    """
    Load all available .npz telemetry files from a subject's telemetry directory.
    Uses memory mapping (mmap_mode='r') for minimal RAM footprint.
    """
    if not telemetry_dir.exists():
        return {}

    telemetry = {}
    mmap_mode = "r" if mmap else None

    # Load elements_meta.json or subject_meta.json if present
    elements_meta = {}
    for meta_name in ["elements_meta.json", "subject_meta.json"]:
        meta_file = telemetry_dir / meta_name
        if meta_file.exists():
            try:
                with open(meta_file, "r", encoding="utf-8") as f:
                    elements_meta.update(json.load(f))
            except Exception:
                pass

    # 1. Elements (Execution hit counts / basic blocks)
    elem_path = telemetry_dir / "elements.npz"
    if elem_path.exists():
        try:
            data = np.load(elem_path, mmap_mode=mmap_mode)
            if "elements" in data:
                telemetry["elements"] = data["elements"]
            else:
                # Per-pair format: wrap in LazyElementsArray
                n_elem = elements_meta.get("n_line") or elements_meta.get("n_covered_lines")
                if not n_elem:
                    raise TelemetryCorruptedError(
                        f"{telemetry_dir}: elements_meta.json has no n_line; refusing to guess the number of elements "
                        "(a default of 1000 silently dropped every line id >= 1000)"
                    )
                n_pairs = elements_meta.get("n_pairs")
                if not n_pairs:
                    # Estimate from keys
                    pids = set()
                    for k in data.files:
                        if "_" in k:
                            try:
                                pids.add(int(k.split("_")[0]))
                            except ValueError:
                                pass
                    n_pairs = max(pids) + 1 if pids else len(data.files)
                telemetry["elements"] = LazyElementsArray(data, n_pairs=n_pairs, n_elements=n_elem, kind="line")
                files = set(data.files)
                for kind in ("branch", "func"):
                    n_k = elements_meta.get(f"n_{kind}")
                    if n_k and any(k.endswith(f"_{kind}") for k in files):
                        telemetry[f"elements_{kind}"] = LazyElementsArray(data, n_pairs=n_pairs, n_elements=n_k, kind=kind)
        except Exception as e:
            raise TelemetryCorruptedError(f"Failed to decode {elem_path}: {e}")

    # 2. Outputs (float64 tensors of y_src, y_fol)
    out_path = telemetry_dir / "outputs.npz"
    if out_path.exists():
        try:
            with np.load(out_path, mmap_mode=mmap_mode) as data:
                # single "outputs" tensor, or per-pair arrays (all kept; previously only data.files[0] was kept)
                telemetry["outputs"] = data["outputs"] if "outputs" in data else {k: data[k] for k in data.files}
        except Exception as e:
            raise TelemetryCorruptedError(f"Failed to decode {out_path}: {e}")

    # 3. Distances (N x N pairwise distance matrix)
    dist_path = telemetry_dir / "distances.npz"
    if dist_path.exists():
        try:
            with np.load(dist_path, mmap_mode=mmap_mode) as data:
                key = "distances" if "distances" in data else data.files[0]
                telemetry["distances"] = data[key]
        except Exception as e:
            raise TelemetryCorruptedError(f"Failed to decode {dist_path}: {e}")

    # 4. Spectra (SBFL fault localization spectrum)
    spec_path = telemetry_dir / "sbfl_spectra.npz"
    if spec_path.exists():
        try:
            with np.load(spec_path, mmap_mode=mmap_mode) as data:
                key = "spectra" if "spectra" in data else data.files[0]
                telemetry["spectra"] = data[key]
        except Exception as e:
            raise TelemetryCorruptedError(f"Failed to decode {spec_path}: {e}")

    return telemetry
