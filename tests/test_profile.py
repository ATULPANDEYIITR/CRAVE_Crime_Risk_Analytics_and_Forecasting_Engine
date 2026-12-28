from __future__ import annotations

import json
from datetime import timedelta

import pandas as pd
import pytest

from crave.profile import build_dataset_profile, save_dataset_profile


def sample_frame() -> pd.DataFrame:
    rows = []
    start = pd.Timestamp("2026-04-01", tz="UTC")
    for day, category in ((0, "THEFT"), (0, "THEFT"), (2, "ASSAULT"), (3, "THEFT")):
        rows.append(
            {
                "incident_id": f"PROFILE-{len(rows) + 1}",
                "timestamp": start + timedelta(days=day, hours=9),
                "latitude": 26.8 + day / 100,
                "longitude": 80.8 + day / 100,
                "crime_type": category,
            }
        )
    return pd.DataFrame(rows)


def test_profile_reports_calendar_coverage_and_aggregate_categories() -> None:
    profile = build_dataset_profile(sample_frame(), precision=2)
    assert profile["profile_version"] == 1
    assert profile["row_count"] == 4
    assert profile["unique_incident_ids"] == 4
    assert profile["temporal"]["calendar_days"] == 4
    assert profile["temporal"]["days_with_incidents"] == 3
    assert profile["temporal"]["zero_incident_days"] == 1
    assert profile["temporal"]["day_coverage_ratio"] == pytest.approx(0.75)
    assert profile["crime_types"][0]["crime_type"] == "THEFT"
    assert profile["crime_types"][0]["incident_count"] == 3
    assert profile["spatial"]["unique_rounded_cells"] >= 1
    assert profile["daily_volume"]["maximum"] == 2


def test_profile_does_not_expose_row_identifiers() -> None:
    serialized = json.dumps(build_dataset_profile(sample_frame()))
    assert "PROFILE-1" not in serialized
    assert "PROFILE-2" not in serialized


def test_profile_rejects_invalid_precision() -> None:
    with pytest.raises(ValueError, match="between 0 and 6"):
        build_dataset_profile(sample_frame(), precision=7)


def test_profile_json_is_written_atomically_and_is_valid(tmp_path) -> None:
    destination = tmp_path / "nested" / "dataset-profile.json"
    profile = build_dataset_profile(sample_frame())
    returned = save_dataset_profile(profile, destination)
    loaded = json.loads(returned.read_text(encoding="utf-8"))
    assert loaded == profile
    assert not list(destination.parent.glob("*.tmp"))


def test_profile_writer_rejects_non_finite_values(tmp_path) -> None:
    with pytest.raises(ValueError, match="JSON-serializable finite values"):
        save_dataset_profile({"invalid": float("nan")}, tmp_path / "profile.json")
