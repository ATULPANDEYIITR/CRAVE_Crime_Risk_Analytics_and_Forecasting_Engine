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
    "predicted_last_day",
    "predicted_14_day_mean",
    "actual_incidents",
)


def _bounded_integer(
    value: int, name: str, minimum: int = 1, maximum: int = 365
) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer.")
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}.")
    return value


def rolling_origin_backtest(
    frame: pd.DataFrame,
    horizon: int = 7,
    min_train_days: int = 28,
    step_days: int | None = None,
) -> pd.DataFrame:
    """Evaluate forecasting methods on chronological, unseen calendar windows.

    Each forecast origin uses only incident records dated on or before that
    origin. Missing calendar dates are retained as zero-count days, including
    a zero-count origin date. By default, origins advance by one forecast
    horizon so evaluation windows do not overlap.

    The output contains the CRAVE trend forecast and two transparent naive
    comparators: the last observed day's count and the recent 14-day mean.
    """
    horizon = _bounded_integer(horizon, "horizon")
    min_train_days = _bounded_integer(
        min_train_days, "min_train_days", minimum=2, maximum=3650
    )
    step = horizon if step_days is None else _bounded_integer(step_days, "step_days")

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

        last_day_baseline = float(training_counts.iloc[-1])
        recent_mean_baseline = float(training_counts.tail(14).mean())
        for horizon_step, (forecast_row, actual) in enumerate(
            zip(forecast.itertuples(index=False), actual_counts.to_numpy(), strict=True), start=1
        ):
            rows.append(
                {
                    "origin_date": origin_date,
                    "date": forecast_row.date,
                    "horizon_step": horizon_step,
                    "predicted_incidents": float(forecast_row.predicted_incidents),
                    "predicted_last_day": last_day_baseline,
                    "predicted_14_day_mean": recent_mean_baseline,
                    "actual_incidents": float(actual),
                }
            )

    if not rows:
        raise ValueError("No complete backtest windows are available.")
    return pd.DataFrame(rows, columns=BACKTEST_COLUMNS)


def _metrics(predicted: np.ndarray, actual: np.ndarray) -> dict[str, float | None]:
    errors = predicted - actual
    absolute_errors = np.abs(errors)
    actual_total = float(actual.sum())
    return {
        "mae": float(absolute_errors.mean()),
        "rmse": float(np.sqrt(np.mean(np.square(errors)))),
        "mean_error": float(errors.mean()),
        "wape": (
            float(absolute_errors.sum() / actual_total)
            if actual_total > 0
            else None
        ),
    }


def _validated_values(results: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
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
    return predicted_values, actual_values


def summarize_backtest(results: pd.DataFrame) -> dict[str, float | int | None]:
    """Calculate out-of-sample error metrics for the CRAVE trend forecast."""
    predicted, actual = _validated_values(results)
    return {
        "prediction_count": int(len(results)),
        "forecast_windows": int(results["origin_date"].nunique()),
        **_metrics(predicted, actual),
    }


def compare_backtest_forecasters(results: pd.DataFrame) -> pd.DataFrame:
    """Compare trend forecasts with last-day and recent-mean naive baselines."""
    _validated_values(results)
    actual = pd.to_numeric(results["actual_incidents"], errors="coerce").to_numpy(
        dtype=float
    )
    methods = (
        ("trend", "predicted_incidents"),
        ("last_day", "predicted_last_day"),
        ("mean_14_day", "predicted_14_day_mean"),
    )
    rows = []
    for method, column in methods:
        predicted = pd.to_numeric(results[column], errors="coerce").to_numpy(
            dtype=float
        )
        if not np.isfinite(predicted).all() or (predicted < 0).any():
            raise ValueError(
                f"{column} must contain finite, non-negative values."
            )
        rows.append({"method": method, **_metrics(predicted, actual)})
    return pd.DataFrame(rows)
