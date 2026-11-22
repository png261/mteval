"""
Fast reading of binary compressed telemetry files (elements, outputs, distances, spectra).
"""

from pathlib import Path
from typing import Dict, Any, Optional
import numpy as np

from mteval.exceptions import TelemetryCorruptedError

def load_telemetry(telemetry_dir: Path, mmap: bool = True) -> Dict[str, Any]:
    """
    Load all available .npz telemetry files from a subject's telemetry directory.
    Uses memory mapping (mmap_mode='r') for minimal RAM footprint.
    """
    if not telemetry_dir.exists():
        return {}

    telemetry = {}
    mmap_mode = "r" if mmap else None

    # 1. Elements (Execution hit counts / basic blocks)
    elem_path = telemetry_dir / "elements.npz"
    if elem_path.exists():
        try:
            with np.load(elem_path, mmap_mode=mmap_mode) as data:
                # Load primary key (first array or 'elements')
                key = "elements" if "elements" in data else data.files[0]
                telemetry["elements"] = data[key]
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
