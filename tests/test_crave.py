from __future__ import annotations

from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
import pytest
from sklearn.exceptions import NotFittedError

from crave.cli import main
from crave.data import CrimeRecord, load_csv, records_to_dataframe, save_csv, validate_dataframe
from crave.features import aggregate_risk_cells, build_features
from crave.forecast import add_risk_level, create_daily_forecast
from crave.model import CrimeRiskModel


def sample_records(count: int = 20) -> list[CrimeRecord]:
    base = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    return [
        CrimeRecord(
            incident_id=f"C{i:03d}",
            timestamp=base + timedelta(days=i),
            latitude=26.85 + (i % 3) * 0.01,
            longitude=80.95 + (i % 2) * 0.01,
            crime_type="THEFT" if i % 2 == 0 else "BURGLARY",
        )
        for i in range(count)
    ]


def sample_frame() -> pd.DataFrame:
    return records_to_dataframe(sample_records())


def test_records_to_dataframe() -> None:
    frame = sample_frame()
    assert len(frame) == 20
    assert set(("incident_id", "timestamp", "latitude", "longitude", "crime_type")) <= set(frame)


def test_empty_records_are_rejected() -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        records_to_dataframe([])


def test_missing_columns_are_rejected() -> None:
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_dataframe(pd.DataFrame({"incident_id": ["A"]}))


def test_missing_and_blank_identifiers_are_rejected() -> None:
    frame = sample_frame()
    frame.loc[0, "incident_id"] = " "
    with pytest.raises(ValueError, match="empty or whitespace"):
        validate_dataframe(frame)


def test_duplicate_identifiers_are_rejected() -> None:
    frame = sample_frame()
    frame.loc[1, "incident_id"] = frame.loc[0, "incident_id"]
    with pytest.raises(ValueError, match="must be unique"):
        validate_dataframe(frame)


@pytest.mark.parametrize(
    ("column", "value"),
    [("latitude", 90.1), ("latitude", -90.1), ("longitude", 180.1), ("longitude", -180.1)],
)
def test_out_of_range_coordinates_are_rejected(column: str, value: float) -> None:
    frame = sample_frame()
    frame.loc[0, column] = value
    with pytest.raises(ValueError, match="must be between"):
        validate_dataframe(frame)


def test_non_finite_coordinates_are_rejected() -> None:
    frame = sample_frame()
    frame.loc[0, "latitude"] = np.inf
    with pytest.raises(ValueError, match="finite"):
        validate_dataframe(frame)


def test_non_numeric_coordinates_are_rejected() -> None:
    frame = sample_frame()
    frame["longitude"] = frame["longitude"].astype(str)
    with pytest.raises(TypeError, match="longitude must be numeric"):
        validate_dataframe(frame)


def test_invalid_timestamp_is_rejected() -> None:
    frame = sample_frame()
    frame["timestamp"] = frame["timestamp"].astype("string")
    frame.loc[0, "timestamp"] = "not-a-date"
    with pytest.raises(ValueError, match="timestamp"):
        validate_dataframe(frame)


def test_blank_crime_type_is_rejected() -> None:
    frame = sample_frame()
    frame.loc[0, "crime_type"] = "  "
    with pytest.raises(ValueError, match="crime_type cannot be empty"):
        validate_dataframe(frame)


def test_csv_load_and_save_round_trip(tmp_path) -> None:
    source = tmp_path / "nested" / "incidents.csv"
    save_csv(sample_frame(), source)
    loaded = load_csv(source)
    assert len(loaded) == 20
    assert str(loaded["timestamp"].dt.tz) == "UTC"
    assert loaded["incident_id"].is_unique


def test_missing_csv_is_reported(tmp_path) -> None:
    with pytest.raises(FileNotFoundError, match="Dataset file not found"):
        load_csv(tmp_path / "missing.csv")


def test_header_only_csv_is_rejected(tmp_path) -> None:
    path = tmp_path / "empty.csv"
    path.write_text("incident_id,timestamp,latitude,longitude,crime_type\n", encoding="utf-8")
    with pytest.raises(ValueError, match="cannot be empty"):
        load_csv(path)


def test_feature_engineering_and_utc_conversion() -> None:
    featured = build_features(sample_frame())
    expected = {
        "hour", "day_of_week", "day_of_month", "month", "year",
        "is_weekend", "hour_sin", "hour_cos", "latitude_grid",
        "longitude_grid", "location_cell",
    }
    assert expected <= set(featured.columns)
    assert len(featured) == 20
    assert featured["hour"].between(0, 23).all()


def test_feature_precision_is_validated() -> None:
    with pytest.raises(ValueError, match="between 0 and 6"):
        build_features(sample_frame(), precision=7)
    with pytest.raises(TypeError, match="integer"):
        build_features(sample_frame(), precision=2.5)


def test_risk_cell_aggregation_is_sorted_and_complete() -> None:
    frame = sample_frame()
    risk_cells = aggregate_risk_cells(frame)
    assert not risk_cells.empty
    assert risk_cells["incident_count"].sum() == len(frame)
    assert risk_cells["risk_score"].is_monotonic_decreasing
    assert {"incident_count", "risk_score", "location_cell"} <= set(risk_cells.columns)


def test_forecast_includes_zero_incident_dates() -> None:
    frame = sample_frame().iloc[[0, 2]].copy()
    frame.loc[2, "timestamp"] = frame.loc[0, "timestamp"] + timedelta(days=2)
    forecast = create_daily_forecast(frame, days=3)
    assert len(forecast) == 3
    assert forecast.iloc[0]["predicted_incidents"] == pytest.approx(2 / 3, abs=0.02)
    assert forecast["date"].is_monotonic_increasing


def test_forecast_horizon_is_bounded() -> None:
    with pytest.raises(ValueError, match="between 1 and 365"):
        create_daily_forecast(sample_frame(), days=0)
    with pytest.raises(ValueError, match="between 1 and 365"):
        create_daily_forecast(sample_frame(), days=366)
    with pytest.raises(TypeError, match="integer"):
        create_daily_forecast(sample_frame(), days=True)


def test_risk_levels_validate_values_and_do_not_mutate_input() -> None:
    source = pd.DataFrame({"predicted_incidents": [1.0, 2.0, 3.0]})
    result = add_risk_level(source)
    assert "risk_level" in result.columns
    assert "risk_level" not in source.columns
    assert set(result["risk_level"]) <= {"LOW", "MEDIUM", "HIGH"}
    with pytest.raises(ValueError, match="finite, non-negative"):
        add_risk_level(pd.DataFrame({"predicted_incidents": [-1.0]}))


def test_model_requires_fit_before_prediction() -> None:
    with pytest.raises(NotFittedError):
        CrimeRiskModel().predict(build_features(sample_frame()))


def test_model_training_prediction_and_evaluation() -> None:
    featured = build_features(sample_frame())
    target = featured["latitude_grid"] + featured["longitude_grid"] + featured["hour"]
    model = CrimeRiskModel(n_estimators=20, random_state=42).fit(featured, target)
    predictions = model.predict(featured)
    metrics = model.evaluate(featured, target)
    assert len(predictions) == len(featured)
    assert np.isfinite(predictions).all()
    assert set(metrics) == {"mae", "rmse"}
    assert all(value >= 0 for value in metrics.values())


def test_model_rejects_bad_target_length_and_nan() -> None:
    featured = build_features(sample_frame())
    with pytest.raises(ValueError, match="length must match"):
        CrimeRiskModel(n_estimators=2).fit(featured, pd.Series([1.0]))
    target = pd.Series(np.ones(len(featured)))
    target.iloc[0] = np.nan
    with pytest.raises(ValueError, match="finite"):
        CrimeRiskModel(n_estimators=2).fit(featured, target)


def test_model_rejects_missing_and_non_finite_features() -> None:
    featured = build_features(sample_frame()).drop(columns=["hour"])
    with pytest.raises(ValueError, match="Missing model feature columns"):
        CrimeRiskModel(n_estimators=2).fit(featured, pd.Series(np.ones(len(featured))))
    featured = build_features(sample_frame())
    featured["hour"] = featured["hour"].astype(float)
    featured.loc[0, "hour"] = np.inf
    with pytest.raises(ValueError, match="finite numeric"):
        CrimeRiskModel(n_estimators=2).fit(featured, pd.Series(np.ones(len(featured))))


def test_model_save_and_load(tmp_path) -> None:
    featured = build_features(sample_frame())
    target = featured["latitude_grid"] + featured["longitude_grid"] + featured["hour"]
    model = CrimeRiskModel(n_estimators=10, random_state=7).fit(featured, target)
    path = tmp_path / "models" / "crave.joblib"
    model.save(path)
    restored = CrimeRiskModel.load(path)
    pd.testing.assert_series_equal(model.predict(featured), restored.predict(featured))


def test_model_load_requires_existing_file(tmp_path) -> None:
    with pytest.raises(FileNotFoundError, match="Model file not found"):
        CrimeRiskModel.load(tmp_path / "missing.joblib")


def test_cli_runs_on_a_valid_csv(tmp_path, capsys) -> None:
    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)
    assert main([str(dataset), "--forecast-days", "3", "--top-cells", "2", "--plain"]) == 0
    output = capsys.readouterr().out
    assert "Incidents loaded: 20" in output
    assert "Daily baseline forecast" in output
    assert "not operationally validated" in output


def test_cli_rejects_invalid_arguments(tmp_path) -> None:
    with pytest.raises(SystemExit) as error:
        main([str(tmp_path / "any.csv"), "--top-cells", "0"])
    assert error.value.code == 2
