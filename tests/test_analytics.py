from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd
import pytest

from crave.analytics import (
    MONTH_NAMES,
    WEEKDAY_NAMES,
    build_temporal_pattern_report,
    save_temporal_pattern_report,
)


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "incident_id": "ANALYTICS-01",
                "timestamp": datetime(2026, 1, 5, 8, 30, tzinfo=timezone.utc),
                "latitude": 26.85,
                "longitude": 80.95,
                "crime_type": "THEFT",
            },
            {
                "incident_id": "ANALYTICS-02",
                "timestamp": datetime(2026, 1, 5, 8, 45, tzinfo=timezone.utc),
                "latitude": 26.86,
                "longitude": 80.96,
                "crime_type": "THEFT",
            },
            {
                "incident_id": "ANALYTICS-03",
                "timestamp": datetime(2026, 1, 6, 14, 0, tzinfo=timezone.utc),
                "latitude": 26.87,
                "longitude": 80.97,
                "crime_type": "BURGLARY",
            },
            {
                "incident_id": "ANALYTICS-04",
                "timestamp": datetime(2026, 2, 7, 23, 0, tzinfo=timezone.utc),
                "latitude": 26.88,
                "longitude": 80.98,
                "crime_type": "THEFT",
            },
        ]
    )


def test_pattern_report_aggregates_all_records_and_normalizes_calendar_buckets() -> None:
    report = build_temporal_pattern_report(sample_frame())

    assert report["record_count"] == 4
    assert report["timezone"] == "UTC"
    assert sum(item["incident_count"] for item in report["weekday_totals"]) == 4
    assert sum(item["incident_count"] for item in report["hour_totals"]) == 4
    assert sum(item["incident_count"] for item in report["month_totals"]) == 4
    assert len(report["weekday_totals"]) == 7
    assert len(report["hour_totals"]) == 24
    assert len(report["month_totals"]) == 12


def test_category_totals_are_ranked_and_shares_sum_to_one() -> None:
    report = build_temporal_pattern_report(sample_frame())

    assert report["crime_type_totals"][0] == {
        "crime_type": "THEFT",
        "incident_count": 3,
        "share_of_total": 0.75,
    }
    assert sum(item["share_of_total"] for item in report["crime_type_totals"]) == 1.0


def test_cross_tabs_reconcile_to_category_totals() -> None:
    report = build_temporal_pattern_report(sample_frame())
    for field in (
        "crime_type_by_weekday",
        "crime_type_by_hour",
        "crime_type_by_month",
    ):
        category_sums: dict[str, int] = {}
        for item in report[field]:
            category_sums[item["crime_type"]] = (
                category_sums.get(item["crime_type"], 0) + item["incident_count"]
            )
        for total in report["crime_type_totals"]:
            assert category_sums[total["crime_type"]] == total["incident_count"]


def test_cross_tab_shares_are_category_normalized() -> None:
    report = build_temporal_pattern_report(sample_frame())

    theft = [
        item for item in report["crime_type_by_weekday"]
        if item["crime_type"] == "THEFT"
    ]
    assert sum(item["share_of_category"] for item in theft) == 1.0


def test_zero_volume_buckets_are_explicit_and_named() -> None:
    report = build_temporal_pattern_report(sample_frame())

    assert report["weekday_totals"][0]["weekday"] == WEEKDAY_NAMES[0]
    assert report["weekday_totals"][2]["incident_count"] == 0
    assert report["month_totals"][0]["month_name"] == MONTH_NAMES[0]
    assert report["month_totals"][11]["month_name"] == MONTH_NAMES[11]
    assert report["hour_totals"][0]["incident_count"] == 0


def test_report_excludes_ids_coordinates_and_row_level_values() -> None:
    report = build_temporal_pattern_report(sample_frame())
    serialized = json.dumps(report)

    assert "ANALYTICS-01" not in serialized
    assert "26.85" not in serialized
    assert "80.95" not in serialized
    assert report["privacy"] == {
        "includes_incident_identifiers": False,
        "includes_coordinates": False,
        "includes_row_level_records": False,
    }


def test_pattern_analysis_does_not_mutate_input() -> None:
    frame = sample_frame()
    original = frame.copy(deep=True)

    build_temporal_pattern_report(frame)

    pd.testing.assert_frame_equal(frame, original)


def test_invalid_incident_data_is_rejected() -> None:
    frame = sample_frame()
    frame.loc[0, "crime_type"] = " "
    with pytest.raises(ValueError, match="crime_type cannot be empty"):
        build_temporal_pattern_report(frame)


def test_pattern_report_writer_is_atomic_and_round_trips_json(tmp_path) -> None:
    report = build_temporal_pattern_report(sample_frame())
    destination = tmp_path / "reports" / "patterns.json"

    saved = save_temporal_pattern_report(report, str(destination))

    assert json.loads(saved.read_text(encoding="utf-8")) == report
    assert not list(destination.parent.glob("*.tmp"))
