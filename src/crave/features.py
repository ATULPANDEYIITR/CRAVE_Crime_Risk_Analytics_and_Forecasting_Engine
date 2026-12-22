from __future__ import annotations

import numpy as np
import pandas as pd

from .data import validate_dataframe


def build_features(frame: pd.DataFrame, precision: int = 2) -> pd.DataFrame:
    """Create UTC time features and rounded geographic cells."""
    if isinstance(precision, bool) or not isinstance(precision, int):
        raise TypeError("precision must be an integer.")
    if not 0 <= precision <= 6:
        raise ValueError("precision must be between 0 and 6 decimal places.")

    validate_dataframe(frame)
    result = frame.copy()
    result["timestamp"] = pd.to_datetime(
        result["timestamp"], errors="coerce", utc=True, format="mixed"
    )
    if result["timestamp"].isna().any():
        raise ValueError("timestamp contains invalid values.")

    hour = result["timestamp"].dt.hour
    result["hour"] = hour
    result["day_of_week"] = result["timestamp"].dt.dayofweek
    result["day_of_month"] = result["timestamp"].dt.day
    result["month"] = result["timestamp"].dt.month
    result["year"] = result["timestamp"].dt.year
    result["is_weekend"] = (result["day_of_week"] >= 5).astype(int)
    result["hour_sin"] = np.sin(2 * np.pi * hour / 24)
    result["hour_cos"] = np.cos(2 * np.pi * hour / 24)

    result["latitude_grid"] = result["latitude"].astype(float).round(precision)
    result["longitude_grid"] = result["longitude"].astype(float).round(precision)
    lat_cells = result["latitude_grid"].map(lambda value: f"{value:.{precision}f}")
    lon_cells = result["longitude_grid"].map(lambda value: f"{value:.{precision}f}")
    result["location_cell"] = lat_cells + "_" + lon_cells
    return result


def aggregate_risk_cells(
    frame: pd.DataFrame, precision: int = 2
) -> pd.DataFrame:
    """Aggregate incidents by rounded geographic cell and rank heuristic scores."""
    featured = build_features(frame, precision=precision)
    grouped = (
        featured.groupby(
            ["latitude_grid", "longitude_grid", "location_cell"],
            as_index=False,
            sort=False,
        )
        .agg(
            incident_count=("incident_id", "count"),
            unique_crime_types=("crime_type", "nunique"),
            weekend_incidents=("is_weekend", "sum"),
        )
    )
    grouped["risk_score"] = (
        grouped["incident_count"]
        + 0.5 * grouped["unique_crime_types"]
        + 0.25 * grouped["weekend_incidents"]
    )
    return grouped.sort_values(
        ["risk_score", "incident_count", "location_cell"],
        ascending=[False, False, True],
        kind="stable",
    ).reset_index(drop=True)
