from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

from . import __version__
from .data import load_csv


def _file_signature(path: Path) -> tuple[int, int, int]:
    stat = path.stat()
    return stat.st_size, stat.st_mtime_ns, stat.st_ino


def build_dataset_manifest(
    dataset_path: str | Path, expected_frame: pd.DataFrame | None = None
) -> dict[str, Any]:
    """Create a reproducibility manifest for one validated CSV dataset.

    The file is parsed and hashed between filesystem-stat checks so the
    manifest fails closed when the source changes during generation. No file
    path, incident identifier, or row-level record is written to the manifest.
    """
    source_path = Path(dataset_path).expanduser()
    if not source_path.is_file():
        raise FileNotFoundError(f"Dataset file not found: {source_path}")

    before = _file_signature(source_path)
    frame = load_csv(source_path)
    if expected_frame is not None:
        if not isinstance(expected_frame, pd.DataFrame):
            raise TypeError("expected_frame must be a pandas DataFrame.")
        try:
            pd.testing.assert_frame_equal(frame, expected_frame, check_exact=True)
        except AssertionError as exc:
            raise RuntimeError(
                "Dataset content no longer matches the data used for analysis."
            ) from exc

    digest = hashlib.sha256()
    bytes_read = 0
    with source_path.open("rb") as source:
        while chunk := source.read(1024 * 1024):
            digest.update(chunk)
            bytes_read += len(chunk)

    after = _file_signature(source_path)
    if before != after or bytes_read != after[0]:
        raise RuntimeError(
            "Dataset changed while generating its provenance manifest; retry with "
            "a stable input file."
        )

    timestamps = pd.to_datetime(
        frame["timestamp"], errors="coerce", utc=True, format="mixed"
    )
    if timestamps.isna().any():
        raise ValueError("timestamp contains invalid values.")

    schema = [
        {"name": str(column), "dtype": str(frame[column].dtype)}
        for column in frame.columns
    ]
    schema_payload = json.dumps(
        schema, ensure_ascii=False, separators=(",", ":"), sort_keys=True
    ).encode("utf-8")

    return {
        "manifest_version": 1,
        "artifact": {
            "format": "csv",
            "sha256": digest.hexdigest(),
            "size_bytes": int(bytes_read),
        },
        "dataset": {
            "record_count": int(len(frame)),
            "columns": [str(column) for column in frame.columns],
            "schema": schema,
            "schema_sha256": hashlib.sha256(schema_payload).hexdigest(),
            "time_range_utc": {
                "start": timestamps.min().isoformat(),
                "end": timestamps.max().isoformat(),
            },
            "timestamp_policy": (
                "Timestamps are normalized to UTC; timezone-naive values "
                "are interpreted as UTC."
            ),
        },
        "environment": {
            "crave_version": __version__,
            "python_version": platform.python_version(),
            "numpy_version": importlib.metadata.version("numpy"),
            "pandas_version": pd.__version__,
            "scikit_learn_version": importlib.metadata.version("scikit-learn"),
            "joblib_version": importlib.metadata.version("joblib"),
        },
        "privacy": {
            "includes_incident_identifiers": False,
            "includes_row_level_records": False,
            "includes_source_file_path": False,
        },
    }


def save_dataset_manifest(
    manifest: dict[str, Any], path: str | Path
) -> Path:
    """Atomically write a finite, JSON-serializable dataset manifest."""
    if not isinstance(manifest, dict):
        raise TypeError("manifest must be a dictionary.")
    try:
        serialized = json.dumps(
            manifest,
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "manifest must contain JSON-serializable finite values."
        ) from exc

    destination = Path(path).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary:
            temporary_path = temporary.name
            temporary.write(serialized)
            temporary.write("\n")
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_path, destination)
    except OSError:
        if temporary_path is not None:
            try:
                os.unlink(temporary_path)
            except FileNotFoundError:
                pass
        raise
    return destination
