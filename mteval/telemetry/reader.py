"""
Fast reading of binary compressed telemetry files (elements, outputs, distances, spectra).
Supports both monolithic 3D matrices and streaming per-pair arrays via LazyElementsArray.
"""

from pathlib import Path
from typing import Dict, Any, Optional, Union
import json
import numpy as np

from mteval.exceptions import TelemetryCorruptedError

class LazyElementsArray:
    """
    Virtual 3D array of shape (N_pairs, 2, N_elements) dynamically backed by
    sparse per-pair index arrays in elements.npz.
    Avoids multi-gigabyte memory allocations for large industrial subjects.
    """
    def __init__(self, npz_data: Any, n_pairs: int, n_elements: int):
        self._npz = npz_data
        self.n_pairs = int(n_pairs)
        self.n_elements = int(n_elements)
        self.shape = (self.n_pairs, 2, self.n_elements)
        self.ndim = 3

        # Index keys for fast O(1) lookup
        self._key_map_a = {}
        self._key_map_b = {}
        for k in self._npz.files:
            if "_a_line" in k:
                parts = k.replace("_a_line", "").split("_")
                try:
                    self._key_map_a[int(parts[-1])] = k
                except ValueError:
                    pass
            elif "_b_line" in k:
                parts = k.replace("_b_line", "").split("_")
                try:
                    self._key_map_b[int(parts[-1])] = k
                except ValueError:
                    pass

        if self._key_map_a and self.n_pairs <= 0:
            self.n_pairs = max(self._key_map_a.keys()) + 1
            self.shape = (self.n_pairs, 2, self.n_elements)

    def __len__(self) -> int:
        return self.n_pairs

    def __getitem__(self, idx: Union[int, slice, list, np.ndarray]) -> np.ndarray:
        if isinstance(idx, (int, np.integer)):
            p_idx = int(idx)
            res = np.zeros((2, self.n_elements), dtype=np.uint8)
            ka = self._key_map_a.get(p_idx, f"{p_idx}_a_line")
            kb = self._key_map_b.get(p_idx, f"{p_idx}_b_line")
            if ka in self._npz:
                la = self._npz[ka]
                la = la[(la >= 0) & (la < self.n_elements)]
                res[0, la] = 1
            if kb in self._npz:
                lb = self._npz[kb]
                lb = lb[(lb >= 0) & (lb < self.n_elements)]
                res[1, lb] = 1
            return res

        if isinstance(idx, slice):
            indices = list(range(*idx.indices(self.n_pairs)))
        elif isinstance(idx, (list, np.ndarray)):
            indices = [int(i) for i in idx]
        else:
            raise IndexError(f"Unsupported indexing type: {type(idx)}")

        out = np.zeros((len(indices), 2, self.n_elements), dtype=np.uint8)
        for r_i, p_idx in enumerate(indices):
            ka = self._key_map_a.get(p_idx, f"{p_idx}_a_line")
            kb = self._key_map_b.get(p_idx, f"{p_idx}_b_line")
            if ka in self._npz:
                la = self._npz[ka]
                la = la[(la >= 0) & (la < self.n_elements)]
                out[r_i, 0, la] = 1
            if kb in self._npz:
                lb = self._npz[kb]
                lb = lb[(lb >= 0) & (lb < self.n_elements)]
                out[r_i, 1, lb] = 1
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
                n_elem = elements_meta.get("n_line") or elements_meta.get("n_covered_lines") or 1000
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
                telemetry["elements"] = LazyElementsArray(data, n_pairs=n_pairs, n_elements=n_elem)
        except Exception as e:
            raise TelemetryCorruptedError(f"Failed to decode {elem_path}: {e}")

    # 2. Outputs (float64 tensors of y_src, y_fol)
    out_path = telemetry_dir / "outputs.npz"
    if out_path.exists():
        try:
            with np.load(out_path, mmap_mode=mmap_mode) as data:
                key = "outputs" if "outputs" in data else data.files[0]
                telemetry["outputs"] = data[key]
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
