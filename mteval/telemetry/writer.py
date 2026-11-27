"""
Serialization of binary compressed telemetry files.
"""

from pathlib import Path
from typing import Optional
import numpy as np

def save_telemetry_array(out_path: Path, array: np.ndarray, key_name: str = "data"):
    """Save an array to compressed .npz format."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out_path, **{key_name: array})  # type: ignore[arg-type]  # numpy stubs read 'allow_pickle' as the 2nd arg

def save_all_telemetry(
    telemetry_dir: Path,
    elements: np.ndarray,
    outputs: Optional[np.ndarray] = None,
    distances: Optional[np.ndarray] = None,
    spectra: Optional[np.ndarray] = None
):
    """Save all four telemetry modalities into the standard schema."""
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    save_telemetry_array(telemetry_dir / "elements.npz", elements, "elements")
    if outputs is not None:
        save_telemetry_array(telemetry_dir / "outputs.npz", outputs, "outputs")
    # Key names follow the dataset template (see dataset/template.py); the reader accepts both.
    if distances is not None:
        save_telemetry_array(telemetry_dir / "distances.npz", distances, "coverage_jaccard")
    if spectra is not None:
        save_telemetry_array(telemetry_dir / "sbfl_spectra.npz", spectra, "realbug_spectra")
