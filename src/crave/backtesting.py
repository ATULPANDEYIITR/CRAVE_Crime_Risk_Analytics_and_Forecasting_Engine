from __future__ import annotations

import numpy as np
import pandas as pd

from .data import validate_dataframe
from .forecast import create_daily_forecast_from_counts

BACKTEST_COLUMNS = (
    "origin_date",
    "date",
    "horizon_step",
    "predicted_incidents",
    "actual_incidents",
)


def _positive_integer(value: int, name: str, maximum: int = 365) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer.")
    if not 1 <= value <= maximum:
        raise ValueError(f"{name} must be between 1 and {maximum}.")
    return value


def rolling_origin_backtest(
    frame: pd.DataFrame,
    horizon: int = 7,
    min_train_days: int = 28,
    step_days: int | None = None,
) -> pd.DataFrame:
    """Evaluate the daily baseline on chronological, unseen calendar windows.

    Each forecast origin uses only incident records dated on or before that
    origin. Missing calendar dates are retained as zero-count days, including
    a zero-count origin date. By default, origins advance by one forecast
    horizon so evaluation windows do not overlap.
    """
    horizon = _positive_integer(horizon, "horizon")
    min_train_days = _positive_integer(min_train_days, "min_train_days", maximum=3650)
    step = horizon if step_days is None else _positive_integer(step_days, "step_days")

    validate_dataframe(frame)
    timestamps = pd.to_datetime(
        frame["timestamp"], errors="coerce", utc=True, format="mixed"
    )
    if timestamps.isna().any():
        raise ValueError("timestamp contains invalid values.")

    dated = frame.assign(timestamp=timestamps)
    observed = (
        dated.assign(date=dated["timestamp"].dt.floor("D"))
        .groupby("date")
        .size()
        .sort_index()
    )
    calendar = pd.date_range(
        start=observed.index.min(),
        end=observed.index.max(),
        freq="D",
        tz="UTC",
    )
    daily = observed.reindex(calendar, fill_value=0).astype(float)

    if len(daily) < min_train_days + horizon:
        raise ValueError(
            "Insufficient calendar history: need at least "
            f"{min_train_days + horizon} days for the requested training window "
            "and forecast horizon."
        )

    rows: list[dict[str, object]] = []
    final_origin = len(daily) - horizon - 1
    for origin_index in range(min_train_days - 1, final_origin + 1, step):
        origin_date = daily.index[origin_index]
        training_counts = daily.iloc[: origin_index + 1]
        forecast = create_daily_forecast_from_counts(training_counts, days=horizon)
        actual_counts = daily.iloc[origin_index + 1 : origin_index + horizon + 1]

        if len(forecast) != horizon or len(actual_counts) != horizon:
            raise RuntimeError("Backtest window alignment failed.")

        for horizon_step, (forecast_row, actual) in enumerate(
            zip(forecast.itertuples(index=False), actual_counts.to_numpy()), start=1
        ):
            rows.append(
                {
                    "origin_date": origin_date,
                    "date": forecast_row.date,
                    "horizon_step": horizon_step,
                    "predicted_incidents": float(forecast_row.predicted_incidents),
                    "actual_incidents": float(actual),
                }
            )

    if not rows:
        raise ValueError("No complete backtest windows are available.")
    return pd.DataFrame(rows, columns=BACKTEST_COLUMNS)


def summarize_backtest(results: pd.DataFrame) -> dict[str, float | int | None]:
    """Calculate out-of-sample MAE, RMSE, signed bias and WAPE."""
    if not isinstance(results, pd.DataFrame):
        raise TypeError("results must be a pandas DataFrame.")
    missing = set(BACKTEST_COLUMNS).difference(results.columns)
    if missing:
        raise ValueError(f"Missing backtest columns: {sorted(missing)}")
    if results.empty:
        raise ValueError("Backtest results cannot be empty.")

    predicted = pd.to_numeric(results["predicted_incidents"], errors="coerce")
    actual = pd.to_numeric(results["actual_incidents"], errors="coerce")
    predicted_values = predicted.to_numpy(dtype=float, na_value=np.nan)
    actual_values = actual.to_numpy(dtype=float, na_value=np.nan)
    if (
        not np.isfinite(predicted_values).all()
        or not np.isfinite(actual_values).all()
        or (predicted_values < 0).any()
        or (actual_values < 0).any()
    ):
        raise ValueError(
            "Backtest predictions and actual values must be finite and non-negative."
        )

    errors = predicted_values - actual_values
    absolute_errors = np.abs(errors)
    actual_total = float(actual_values.sum())
    return {
        "prediction_count": int(len(results)),
        "forecast_windows": int(results["origin_date"].nunique()),
        "mae": float(absolute_errors.mean()),
        "rmse": float(np.sqrt(np.mean(np.square(errors)))),
        "mean_error": float(errors.mean()),
        "wape": (
            float(absolute_errors.sum() / actual_total)
            if actual_total > 0
            else None
        ),
    }
