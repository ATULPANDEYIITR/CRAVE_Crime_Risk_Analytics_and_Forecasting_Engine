from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

from .data import validate_dataframe
from .features import build_features


def build_dataset_profile(
    frame: pd.DataFrame, precision: int = 2
) -> dict[str, Any]:
    """Build a privacy-conscious aggregate profile of a validated incident dataset.

    The profile contains totals, date coverage, category counts, rounded-cell
    counts, coordinate bounds, and daily-volume summaries. It never includes
    incident identifiers or row-level records.
    """
    validate_dataframe(frame)
    featured = build_features(frame, precision=precision)
    timestamps = pd.to_datetime(
        frame["timestamp"], errors="coerce", utc=True, format="mixed"
    )
    if timestamps.isna().any():
        raise ValueError("timestamp contains invalid values.")

    daily_counts = (
        pd.DataFrame({"timestamp": timestamps})
        .assign(date=lambda data: data["timestamp"].dt.floor("D"))
        .groupby("date")
        .size()
        .sort_index()
    )
    calendar = pd.date_range(
        start=daily_counts.index.min(),
        end=daily_counts.index.max(),
        freq="D",
        tz="UTC",
    )
    complete_daily_counts = daily_counts.reindex(calendar, fill_value=0)
    crime_counts = frame["crime_type"].value_counts()
    categories = [
        {
            "crime_type": str(category),
            "incident_count": int(count),
            "share": round(float(count) / len(frame), 6),
        }
        for category, count in sorted(
            crime_counts.items(), key=lambda item: (-int(item[1]), str(item[0]))
        )
    ]

    return {
        "profile_version": 1,
        "row_count": int(len(frame)),
        "unique_incident_ids": int(frame["incident_id"].nunique()),
        "temporal": {
            "start_utc": timestamps.min().isoformat(),
            "end_utc": timestamps.max().isoformat(),
            "calendar_days": int(len(calendar)),
            "days_with_incidents": int(daily_counts.size),
            "zero_incident_days": int(len(calendar) - daily_counts.size),
            "day_coverage_ratio": round(
                float(daily_counts.size) / len(calendar), 6
            ),
        },
        "spatial": {
            "grid_precision": precision,
            "unique_rounded_cells": int(featured["location_cell"].nunique()),
            "latitude_min": float(frame["latitude"].min()),
            "latitude_max": float(frame["latitude"].max()),
            "longitude_min": float(frame["longitude"].min()),
            "longitude_max": float(frame["longitude"].max()),
        },
        "crime_types": categories,
        "daily_volume": {
            "mean": float(complete_daily_counts.mean()),
            "median": float(complete_daily_counts.median()),
            "p95": float(complete_daily_counts.quantile(0.95)),
            "maximum": int(complete_daily_counts.max()),
        },
    }


def save_dataset_profile(profile: dict[str, Any], path: str | Path) -> Path:
    """Atomically write an aggregate dataset profile as UTF-8 JSON."""
    if not isinstance(profile, dict):
        raise TypeError("profile must be a dictionary.")
    try:
        serialized = json.dumps(
            profile, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False
        )
    except (TypeError, ValueError) as exc:
        raise ValueError("profile must contain JSON-serializable finite values.") from exc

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
