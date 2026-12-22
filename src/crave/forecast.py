from __future__ import annotations

from datetime import timedelta

import numpy as np
import pandas as pd

from .data import validate_dataframe

MAX_FORECAST_DAYS = 365


def create_daily_forecast(
    frame: pd.DataFrame, days: int = 7
) -> pd.DataFrame:
    """Project daily incident counts with a simple recent linear trend.

    Missing historical dates are treated as zero-incident days. This is a
    transparent baseline, not a validated operational prediction model.
    """
    if isinstance(days, bool) or not isinstance(days, int):
        raise TypeError("days must be an integer.")
    if not 1 <= days <= MAX_FORECAST_DAYS:
        raise ValueError(f"days must be between 1 and {MAX_FORECAST_DAYS}.")

    validate_dataframe(frame)
    data = frame.copy()
    data["timestamp"] = pd.to_datetime(
        data["timestamp"], errors="coerce", utc=True, format="mixed"
    )
    if data["timestamp"].isna().any():
        raise ValueError("timestamp contains invalid values.")

    daily_counts = (
        data.assign(date=data["timestamp"].dt.floor("D"))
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
    daily = daily_counts.reindex(calendar, fill_value=0).tail(14)
    baseline = float(daily.mean())

    if len(daily) >= 2:
        x_values = np.arange(len(daily), dtype=float)
        y_values = daily.to_numpy(dtype=float)
        slope = float(np.polyfit(x_values, y_values, 1)[0])
    else:
        slope = 0.0

    last_date = daily.index.max()
    trend = (
        "increasing" if slope > 0.05 else "decreasing" if slope < -0.05 else "stable"
    )
    rows = []
    for offset in range(1, days + 1):
        predicted = max(0.0, baseline + slope * offset)
        rows.append(
            {
                "date": last_date + timedelta(days=offset),
                "predicted_incidents": round(predicted, 2),
                "trend": trend,
            }
        )
    return pd.DataFrame(rows)


def add_risk_level(forecast: pd.DataFrame) -> pd.DataFrame:
    """Add relative LOW/MEDIUM/HIGH bands to a forecast without mutating it."""
    if not isinstance(forecast, pd.DataFrame):
        raise TypeError("forecast must be a pandas DataFrame.")
    if "predicted_incidents" not in forecast.columns:
        raise ValueError("forecast must contain predicted_incidents.")
    if forecast.empty:
        raise ValueError("forecast cannot be empty.")

    values = pd.to_numeric(forecast["predicted_incidents"], errors="coerce")
    numeric = values.to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(numeric).all() or (numeric < 0).any():
        raise ValueError("predicted_incidents must contain finite, non-negative values.")

    result = forecast.copy()
    result["predicted_incidents"] = values.astype(float)
    q1 = float(values.quantile(0.33))
    q2 = float(values.quantile(0.66))
    result["risk_level"] = values.map(
        lambda value: "LOW" if value <= q1 else "MEDIUM" if value <= q2 else "HIGH"
    )
    return result
