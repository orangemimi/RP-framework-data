"""Position-specific continuous consistency ranges (Sections 4.2–4.3)."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def data_path(relative_path):
    """Resolve checked-out data, with an optional verified local LFS cache."""
    path = ROOT / relative_path
    if path.suffix == ".csv":
        with path.open("rb") as stream:
            is_pointer = stream.read(80).startswith(b"version https://git-lfs.github.com/spec/")
        if is_pointer:
            cached = ROOT / ".data-cache" / relative_path
            if not cached.exists():
                raise RuntimeError(f"{relative_path} is a Git LFS pointer. Run git lfs pull first.")
            import hashlib
            expected = path.read_text().split("oid sha256:")[1].splitlines()[0]
            if hashlib.sha256(cached.read_bytes()).hexdigest() != expected:
                raise ValueError(f"LFS cache checksum mismatch: {relative_path}")
            return cached
    return path


def load_sequence(reproduced_path, original_path, repetitions=1000):
    """Rows are corresponding positions; only Out1…OutR define the range."""
    frame = pd.read_csv(data_path(reproduced_path))
    baseline = pd.read_csv(data_path(original_path))
    columns = [f"Out{i}" for i in range(1, repetitions + 1)]
    reproduced = frame.loc[:, columns].to_numpy(dtype=float)
    original = baseline.loc[:, "Out0"].to_numpy(dtype=float)
    return original, reproduced


def evaluate_minmax(original, reproduced):
    """Evaluate Equation (4) using C_i = [min_r Out_r,i, max_r Out_r,i].

    reproduced has shape (positions, repetitions); original has one value
    per position. Bounds exclude the original values and include endpoints.
    """
    original = np.asarray(original, dtype=float)
    reproduced = np.asarray(reproduced, dtype=float)
    if original.ndim != 1 or reproduced.ndim != 2:
        raise ValueError("Expected original (K,) and reproduced (K, R).")
    if reproduced.shape[0] != original.size or 0 in reproduced.shape:
        raise ValueError("Original and reproduced positions must correspond and be nonempty.")
    if not np.isfinite(original).all() or not np.isfinite(reproduced).all():
        raise ValueError("All original and reproduced values must be finite.")

    lower = reproduced.min(axis=1)
    upper = reproduced.max(axis=1)
    original_inside = (original >= lower) & (original <= upper)
    reproduced_inside = ((reproduced >= lower[:, None]) &
                         (reproduced <= upper[:, None]))
    reproduced_fraction = reproduced_inside.mean(axis=1)
    local_similarity = original_inside.astype(float) * reproduced_fraction
    return {
        "lower": lower, "upper": upper,
        "original_inside": original_inside,
        "reproduced_fraction": reproduced_fraction,
        "local_similarity": local_similarity,
        "score": float(local_similarity.mean()),
        "positions": int(original.size),
        "repetitions": int(reproduced.shape[1]),
    }
