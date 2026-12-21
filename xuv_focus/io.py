"""Read the mirror position and camera images for one HDF5 run."""
from dataclasses import dataclass
from pathlib import Path

import h5py
import numpy as np

CAMERA = "cdi_spect_mcp_camera"
STAGE = "__meta/meta_sources/M111 Delay Stage/data/target_position"


@dataclass
class Run:
    run_id: int
    position_mm: float  # target position of the focusing-mirror stage
    shots: np.ndarray  # (n_shots, height, width), raw camera counts


def run_path(data_dir, run_id):
    return Path(data_dir) / f"run_{run_id:06d}" / f"run{run_id:06d}_DA01_00000.h5"


def load_run(data_dir, run_id):
    with h5py.File(run_path(data_dir, run_id), "r") as f:
        camera = f[CAMERA]
        shots = [camera[k]["image"][:] for k in sorted(camera) if "image" in camera[k]]
        position = float(f[STAGE][()])
    if not shots:
        raise ValueError(f"run {run_id} contains no camera images")
    return Run(run_id, position, np.stack(shots))
