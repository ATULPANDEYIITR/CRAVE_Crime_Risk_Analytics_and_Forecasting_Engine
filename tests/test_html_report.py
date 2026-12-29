from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd
import pytest

from crave.analytics import build_temporal_pattern_report
from crave.features import aggregate_risk_cells
from crave.forecast import add_risk_level, create_daily_forecast
from crave.html_report import build_html_report, save_html_report


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "incident_id": "HTML-001",
                "timestamp": datetime(2026, 10, 1, 8, tzinfo=timezone.utc),
                "latitude": 26.85,
                "longitude": 80.95,
                "crime_type": "THEFT",
            },
            {
                "incident_id": "HTML-002",
                "timestamp": datetime(2026, 10, 2, 12, tzinfo=timezone.utc),
                "latitude": 26.86,
                "longitude": 80.96,
                "crime_type": "BURGLARY",
            },
            {
                "incident_id": "HTML-003",
                "timestamp": datetime(2026, 10, 4, 17, tzinfo=timezone.utc),
                "latitude": 26.85,
                "longitude": 80.95,
                "crime_type": "THEFT",
            },
        ]
    )


def build_sample_report() -> str:
    frame = sample_frame()
    return build_html_report(
        frame,
        aggregate_risk_cells(frame),
        add_risk_level(create_daily_forecast(frame, days=4)),
        build_temporal_pattern_report(frame),
    )


def test_html_report_is_standalone_and_contains_dashboard_sections() -> None:
    report = build_sample_report()

    assert report.startswith("<!doctype html>")
    assert '<html lang="en">' in report
    assert "Geographic aggregates" in report
    assert "Forecast outlook" in report
    assert "Category composition" in report
    assert "Responsible interpretation" in report
    assert "Offline report" in report
    assert "https://cdn." not in report
    assert "https://fonts." not in report


def test_html_report_provides_search_and_sort_interactions() -> None:
    report = build_sample_report()

    assert 'id="cell-filter"' in report
    assert 'data-column="1"' in report
    assert 'addEventListener("input"' in report
    assert 'addEventListener("click"' in report
    assert "toLocaleLowerCase" in report


def test_html_report_escapes_untrusted_category_labels() -> None:
    frame = sample_frame()
    frame.loc[0, "crime_type"] = "<script>alert('x')</script>"
    report = build_html_report(
        frame,
        aggregate_risk_cells(frame),
        add_risk_level(create_daily_forecast(frame, days=3)),
        build_temporal_pattern_report(frame),
    )

    assert "&lt;script&gt;alert(&#x27;x&#x27;)&lt;/script&gt;" in report
    assert "<script>alert('x')</script>" not in report


def test_html_report_does_not_include_incident_identifiers() -> None:
    report = build_sample_report()

    assert "HTML-001" not in report
    assert "HTML-002" not in report
    assert "HTML-003" not in report


def test_html_report_rejects_empty_inputs() -> None:
    frame = sample_frame()
    with pytest.raises(ValueError, match="non-empty validated dataset"):
        build_html_report(
            frame.iloc[0:0],
            aggregate_risk_cells(frame),
            add_risk_level(create_daily_forecast(frame, days=1)),
            build_temporal_pattern_report(frame),
        )


def test_html_report_write_is_atomic_and_round_trips(tmp_path) -> None:
    report = build_sample_report()
    destination = tmp_path / "reports" / "dashboard.html"

    saved = save_html_report(report, destination)

    assert saved.read_text(encoding="utf-8") == report
    assert not list(destination.parent.glob("*.tmp"))


def test_html_report_writer_rejects_non_html_content(tmp_path) -> None:
    with pytest.raises(ValueError, match="complete HTML document"):
        save_html_report("not html", tmp_path / "dashboard.html")
