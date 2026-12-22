from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = (
    "incident_id",
    "timestamp",
    "latitude",
    "longitude",
    "crime_type",
)


@dataclass(frozen=True)
class CrimeRecord:
    """One synthetic or otherwise appropriately authorised crime incident."""

    incident_id: str
    timestamp: datetime
    latitude: float
    longitude: float
    crime_type: str


def validate_dataframe(frame: pd.DataFrame) -> None:
    """Validate the CRAVE incident schema without mutating the input frame."""
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Crime data must be provided as a pandas DataFrame.")

    missing = set(REQUIRED_COLUMNS).difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if frame.empty:
        raise ValueError("Crime dataset cannot be empty.")

    incident_ids = frame["incident_id"]
    if incident_ids.isna().any():
        raise ValueError("incident_id cannot contain missing values.")
    normalized_ids = incident_ids.astype("string").str.strip()
    if normalized_ids.eq("").any():
        raise ValueError("incident_id cannot be empty or whitespace.")
    if normalized_ids.duplicated().any():
        raise ValueError("incident_id values must be unique.")

    timestamps = pd.to_datetime(
        frame["timestamp"], errors="coerce", utc=True, format="mixed"
    )
    if timestamps.isna().any():
        raise ValueError("timestamp contains missing or invalid values.")

    for column, lower, upper in (
        ("latitude", -90.0, 90.0),
        ("longitude", -180.0, 180.0),
    ):
        values = frame[column]
        if not pd.api.types.is_numeric_dtype(values):
            raise TypeError(f"{column} must be numeric.")
        numeric = values.to_numpy(dtype=float, na_value=np.nan)
        if not np.isfinite(numeric).all():
            raise ValueError(f"{column} must contain only finite, non-missing values.")
        if ((numeric < lower) | (numeric > upper)).any():
            raise ValueError(f"{column} values must be between {lower:g} and {upper:g}.")

    crime_types = frame["crime_type"]
    if crime_types.isna().any():
        raise ValueError("crime_type cannot contain missing values.")
    if not crime_types.map(lambda value: isinstance(value, str)).all():
        raise TypeError("crime_type values must be strings.")
    if crime_types.str.strip().eq("").any():
        raise ValueError("crime_type cannot be empty or whitespace.")


def records_to_dataframe(records: Iterable[CrimeRecord]) -> pd.DataFrame:
    """Convert records to a validated DataFrame, including empty-input handling."""
    rows = [
        {
            "incident_id": record.incident_id,
            "timestamp": record.timestamp,
            "latitude": record.latitude,
            "longitude": record.longitude,
            "crime_type": record.crime_type,
        }
        for record in records
    ]
    frame = pd.DataFrame(rows, columns=REQUIRED_COLUMNS)
    validate_dataframe(frame)
    return frame


def load_csv(path: str | Path) -> pd.DataFrame:
    """Load a CSV and normalize timestamps to UTC before validating it."""
    csv_path = Path(path).expanduser()
    if not csv_path.is_file():
        raise FileNotFoundError(f"Dataset file not found: {csv_path}")

    try:
        frame = pd.read_csv(csv_path)
    except pd.errors.EmptyDataError as exc:
        raise ValueError(f"Dataset CSV is empty: {csv_path}") from exc

    if "timestamp" in frame.columns:
        frame["timestamp"] = pd.to_datetime(
            frame["timestamp"], errors="coerce", utc=True, format="mixed"
        )
    validate_dataframe(frame)
    return frame


def save_csv(frame: pd.DataFrame, path: str | Path) -> None:
    """Validate and save incident records, creating parent directories as needed."""
    validate_dataframe(frame)
    output_path = Path(path).expanduser()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_path, index=False)
