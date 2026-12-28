from __future__ import annotations

from datetime import timedelta

import numpy as np
import pandas as pd

from .data import validate_dataframe

MAX_FORECAST_DAYS = 365


def _validate_horizon(days: int) -> None:
    if isinstance(days, bool) or not isinstance(days, int):
        raise TypeError("days must be an integer.")
    if not 1 <= days <= MAX_FORECAST_DAYS:
        raise ValueError(f"days must be between 1 and {MAX_FORECAST_DAYS}.")


def create_daily_forecast_from_counts(
    daily_counts: pd.Series, days: int = 7
) -> pd.DataFrame:
    """Forecast from a dated count series, preserving zero-count calendar days.

    The series index may contain dates or timestamps. Duplicate calendar dates
    are summed, missing calendar dates are filled with zero, and the forecast
    starts after the final date represented by the input series.
    """
    _validate_horizon(days)
    if not isinstance(daily_counts, pd.Series):
        raise TypeError("daily_counts must be a pandas Series.")
    if daily_counts.empty:
        raise ValueError("daily_counts cannot be empty.")

    dates = pd.to_datetime(daily_counts.index, errors="coerce", utc=True)
    if dates.isna().any():
        raise ValueError("daily_counts index must contain valid dates.")

    numeric = pd.to_numeric(daily_counts, errors="coerce")
    values = numeric.to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("daily_counts must contain finite, non-negative values.")

    dated_counts = pd.Series(
        values,
        index=pd.DatetimeIndex(dates).floor("D"),
        dtype=float,
    )
    normalized = dated_counts.groupby(level=0).sum().sort_index()
    calendar = pd.date_range(
        start=normalized.index.min(),
        end=normalized.index.max(),
        freq="D",
        tz="UTC",
    )
    recent = normalized.reindex(calendar, fill_value=0).tail(14)
    baseline = float(recent.mean())

    if len(recent) >= 2:
        x_values = np.arange(len(recent), dtype=float)
        y_values = recent.to_numpy(dtype=float)
        slope = float(np.polyfit(x_values, y_values, 1)[0])
    else:
        slope = 0.0

    last_date = recent.index.max()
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


def create_daily_forecast(
    frame: pd.DataFrame, days: int = 7
) -> pd.DataFrame:
    """Project daily incident counts with a simple recent linear trend.

    Missing historical dates are treated as zero-incident days. This is a
    transparent baseline, not a validated operational prediction model.
    """
    _validate_horizon(days)
    validate_dataframe(frame)
    timestamps = pd.to_datetime(
        frame["timestamp"], errors="coerce", utc=True, format="mixed"
    )
    if timestamps.isna().any():
        raise ValueError("timestamp contains invalid values.")

    daily_counts = (
        frame.assign(timestamp=timestamps)
        .assign(date=lambda data: data["timestamp"].dt.floor("D"))
        .groupby("date")
        .size()
        .sort_index()
    )
    return create_daily_forecast_from_counts(daily_counts, days=days)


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
