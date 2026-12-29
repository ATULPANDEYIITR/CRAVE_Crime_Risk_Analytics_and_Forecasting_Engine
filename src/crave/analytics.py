from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from .data import validate_dataframe
from .jsonio import save_json_document

WEEKDAY_NAMES = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)
MONTH_NAMES = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)


def _count_records(
    grouped: pd.Series,
    *,
    key_name: str,
    label_name: str | None = None,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for key, count in grouped.items():
        record: dict[str, Any] = {
            key_name: int(key),
            "incident_count": int(count),
        }
        if label_name == "weekday":
            record["weekday"] = WEEKDAY_NAMES[int(key)]
        elif label_name == "month":
            record["month_name"] = MONTH_NAMES[int(key) - 1]
        records.append(record)
    return records


def build_temporal_pattern_report(frame: pd.DataFrame) -> dict[str, Any]:
    """Summarize incident categories across UTC weekday, hour, and month buckets.

    The report contains aggregate counts only. It deliberately excludes
    incident identifiers, coordinates, and row-level records. Cross-tab
    shares are calculated within each crime category to make categories with
    different total volumes easier to compare descriptively.
    """
    validate_dataframe(frame)
    timestamps = pd.to_datetime(
        frame["timestamp"], errors="coerce", utc=True, format="mixed"
    )
    if timestamps.isna().any():
        raise ValueError("timestamp contains invalid values.")

    data = pd.DataFrame(
        {
            "crime_type": frame["crime_type"].astype("string").str.strip(),
            "timestamp": timestamps,
        }
    )
    data["day_of_week"] = data["timestamp"].dt.dayofweek
    data["hour"] = data["timestamp"].dt.hour
    data["month"] = data["timestamp"].dt.month

    category_counts = data.groupby("crime_type", sort=True).size()
    category_totals = [
        {
            "crime_type": str(category),
            "incident_count": int(count),
            "share_of_total": round(float(count) / len(data), 6),
        }
        for category, count in sorted(
            category_counts.items(), key=lambda item: (-int(item[1]), str(item[0]))
        )
    ]
    category_sizes = {
        str(category): int(count) for category, count in category_counts.items()
    }

    weekday_counts = data.groupby("day_of_week").size().reindex(range(7), fill_value=0)
    hour_counts = data.groupby("hour").size().reindex(range(24), fill_value=0)
    month_counts = data.groupby("month").size().reindex(range(1, 13), fill_value=0)

    def cross_tab(column: str, bucket_name: str) -> list[dict[str, Any]]:
        grouped = (
            data.groupby(["crime_type", column], sort=True)
            .size()
            .rename("incident_count")
            .reset_index()
            .sort_values(["crime_type", column], kind="stable")
        )
        rows: list[dict[str, Any]] = []
        for row in grouped.itertuples(index=False):
            crime_type = str(row.crime_type)
            bucket = int(getattr(row, column))
            count = int(row.incident_count)
            item: dict[str, Any] = {
                "crime_type": crime_type,
                bucket_name: bucket,
                "incident_count": count,
                "share_of_category": round(count / category_sizes[crime_type], 6),
            }
            if bucket_name == "weekday":
                item["weekday_name"] = WEEKDAY_NAMES[bucket]
            elif bucket_name == "month":
                item["month_name"] = MONTH_NAMES[bucket - 1]
            rows.append(item)
        return rows

    return {
        "analysis_version": 1,
        "record_count": int(len(data)),
        "timezone": "UTC",
        "time_range_utc": {
            "start": timestamps.min().isoformat(),
            "end": timestamps.max().isoformat(),
        },
        "crime_type_totals": category_totals,
        "weekday_totals": _count_records(
            weekday_counts, key_name="day_of_week", label_name="weekday"
        ),
        "hour_totals": _count_records(hour_counts, key_name="hour"),
        "month_totals": _count_records(
            month_counts, key_name="month", label_name="month"
        ),
        "crime_type_by_weekday": cross_tab("day_of_week", "weekday"),
        "crime_type_by_hour": cross_tab("hour", "hour"),
        "crime_type_by_month": cross_tab("month", "month"),
        "privacy": {
            "includes_incident_identifiers": False,
            "includes_coordinates": False,
            "includes_row_level_records": False,
        },
        "interpretation": (
            "Descriptive aggregate counts only. These patterns do not establish "
            "causation, individual risk, or operationally valid predictions."
        ),
    }


def save_temporal_pattern_report(
    report: dict[str, Any], path: str | Path
) -> Path:
    """Atomically write an aggregate temporal-pattern report as JSON."""
    return save_json_document(report, path, document_name="pattern report")
