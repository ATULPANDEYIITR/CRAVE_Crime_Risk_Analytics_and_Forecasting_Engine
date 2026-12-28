from __future__ import annotations

from datetime import timedelta

import numpy as np
import pandas as pd
import pytest

from crave.backtesting import (
    compare_backtest_forecasters,
    rolling_origin_backtest,
    summarize_backtest,
)
from crave.forecast import create_daily_forecast_from_counts


def incident_frame(days: int = 45, zero_days: set[int] | None = None) -> pd.DataFrame:
    zero_days = zero_days or set()
    rows = []
    start = pd.Timestamp("2026-01-01", tz="UTC")
    incident_number = 0
    for day_index in range(days):
        if day_index in zero_days:
            continue
        for event_number in range(1 + day_index % 3):
            incident_number += 1
            rows.append(
                {
                    "incident_id": f"BT-{incident_number:05d}",
                    "timestamp": start + timedelta(days=day_index, hours=8 + event_number),
                    "latitude": 26.80 + (day_index % 5) / 100,
                    "longitude": 80.80 + (day_index % 7) / 100,
                    "crime_type": "THEFT" if event_number % 2 == 0 else "ASSAULT",
                }
            )
    return pd.DataFrame(rows)


def test_forecast_from_counts_anchors_after_last_zero_count_day() -> None:
    dates = pd.to_datetime(["2026-01-01", "2026-01-03"], utc=True)
    counts = pd.Series([2, 1], index=dates)
    result = create_daily_forecast_from_counts(counts, days=2)
    assert result["date"].tolist() == list(
        pd.to_datetime(["2026-01-04", "2026-01-05"], utc=True)
    )


def test_forecast_from_counts_rejects_invalid_values() -> None:
    dates = pd.to_datetime(["2026-01-01", "2026-01-02"], utc=True)
    with pytest.raises(ValueError, match="finite, non-negative"):
        create_daily_forecast_from_counts(pd.Series([1, np.inf], index=dates))
    with pytest.raises(ValueError, match="valid dates"):
        create_daily_forecast_from_counts(pd.Series([1], index=["not-a-date"]))


def test_rolling_backtest_uses_calendar_origin_even_when_origin_has_zero_events() -> None:
    frame = incident_frame(days=45, zero_days={13, 20})
    results = rolling_origin_backtest(
        frame, horizon=4, min_train_days=14, step_days=7
    )
    origins = results["origin_date"].drop_duplicates().tolist()
    assert pd.Timestamp("2026-01-14", tz="UTC") in origins
    assert pd.Timestamp("2026-01-21", tz="UTC") in origins

    first_origin = pd.Timestamp("2026-01-14", tz="UTC")
    first_window = results.loc[results["origin_date"] == first_origin]
    assert first_window["date"].tolist() == list(
        pd.date_range("2026-01-15", periods=4, freq="D", tz="UTC")
    )


def test_rolling_backtest_only_scores_dates_after_each_origin() -> None:
    results = rolling_origin_backtest(
        incident_frame(), horizon=5, min_train_days=14, step_days=5
    )
    assert (results["date"] > results["origin_date"]).all()
    assert results.groupby("origin_date").size().eq(5).all()
    assert results["predicted_incidents"].ge(0).all()
    assert results["actual_incidents"].ge(0).all()


def test_rolling_backtest_rejects_insufficient_calendar_history() -> None:
    with pytest.raises(ValueError, match="Insufficient calendar history"):
        rolling_origin_backtest(
            incident_frame(days=16), horizon=3, min_train_days=14
        )


@pytest.mark.parametrize(
    ("kwargs", "error", "message"),
    [
        ({"horizon": True}, TypeError, "horizon must be an integer"),
        ({"horizon": 0}, ValueError, "horizon must be between"),
        ({"min_train_days": 1}, ValueError, "min_train_days must be between 2"),
        ({"min_train_days": 14.5}, TypeError, "min_train_days must be an integer"),
        ({"step_days": 0}, ValueError, "step_days must be between"),
    ],
)
def test_rolling_backtest_validates_configuration(kwargs, error, message) -> None:
    with pytest.raises(error, match=message):
        rolling_origin_backtest(incident_frame(), **kwargs)


def test_backtest_summary_metrics_are_correct() -> None:
    results = pd.DataFrame(
        {
            "origin_date": pd.to_datetime(["2026-01-01", "2026-01-01"], utc=True),
            "date": pd.to_datetime(["2026-01-02", "2026-01-03"], utc=True),
            "horizon_step": [1, 2],
            "predicted_incidents": [2.0, 4.0],
            "predicted_last_day": [2.0, 4.0],
            "predicted_14_day_mean": [2.0, 4.0],
            "actual_incidents": [1.0, 5.0],
        }
    )
    summary = summarize_backtest(results)
    assert summary["prediction_count"] == 2
    assert summary["forecast_windows"] == 1
    assert summary["mae"] == pytest.approx(1.0)
    assert summary["rmse"] == pytest.approx(1.0)
    assert summary["mean_error"] == pytest.approx(0.0)
    assert summary["wape"] == pytest.approx(2 / 6)


def test_backtest_comparison_includes_naive_baselines() -> None:
    results = pd.DataFrame(
        {
            "origin_date": pd.to_datetime(["2026-01-01"], utc=True),
            "date": pd.to_datetime(["2026-01-02"], utc=True),
            "horizon_step": [1],
            "predicted_incidents": [2.0],
            "predicted_last_day": [1.0],
            "predicted_14_day_mean": [3.0],
            "actual_incidents": [2.0],
        }
    )
    comparison = compare_backtest_forecasters(results)
    assert comparison["method"].tolist() == ["trend", "last_day", "mean_14_day"]
    assert comparison.loc[0, "mae"] == pytest.approx(0.0)
    assert comparison.loc[1, "mae"] == pytest.approx(1.0)
    assert comparison.loc[2, "mae"] == pytest.approx(1.0)


def test_backtest_summary_handles_zero_actual_total() -> None:
    results = pd.DataFrame(
        {
            "origin_date": pd.to_datetime(["2026-01-01"], utc=True),
            "date": pd.to_datetime(["2026-01-02"], utc=True),
            "horizon_step": [1],
            "predicted_incidents": [0.0],
            "predicted_last_day": [0.0],
            "predicted_14_day_mean": [0.0],
            "actual_incidents": [0.0],
        }
    )
    assert summarize_backtest(results)["wape"] is None


def test_backtest_summary_rejects_non_finite_values() -> None:
    results = pd.DataFrame(
        {
            "origin_date": pd.to_datetime(["2026-01-01"], utc=True),
            "date": pd.to_datetime(["2026-01-02"], utc=True),
            "horizon_step": [1],
            "predicted_incidents": [np.inf],
            "predicted_last_day": [1.0],
            "predicted_14_day_mean": [1.0],
            "actual_incidents": [0.0],
        }
    )
    with pytest.raises(ValueError, match="finite and non-negative"):
        summarize_backtest(results)
