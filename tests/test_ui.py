from __future__ import annotations

from io import StringIO

import pandas as pd
from rich.console import Console

from crave.ui import create_console, render_dashboard, render_plain_report, status_context


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "incident_id": "UI-001",
                "timestamp": pd.Timestamp("2026-09-01T08:00:00Z"),
                "latitude": 26.85,
                "longitude": 80.95,
                "crime_type": "THEFT",
            },
            {
                "incident_id": "UI-002",
                "timestamp": pd.Timestamp("2026-09-02T12:00:00Z"),
                "latitude": 26.86,
                "longitude": 80.96,
                "crime_type": "BURGLARY",
            },
        ]
    )


def sample_outputs() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    risk_cells = pd.DataFrame(
        [
            {
                "location_cell": "26.85_80.95",
                "incident_count": 1,
                "unique_crime_types": 1,
                "weekend_incidents": 0,
                "risk_score": 1.5,
            },
            {
                "location_cell": "26.86_80.96",
                "incident_count": 1,
                "unique_crime_types": 1,
                "weekend_incidents": 0,
                "risk_score": 1.5,
            },
        ]
    )
    forecast = pd.DataFrame(
        [
            {
                "date": pd.Timestamp("2026-09-03", tz="UTC"),
                "predicted_incidents": 1.25,
                "trend": "stable",
                "risk_level": "LOW",
            },
            {
                "date": pd.Timestamp("2026-09-04", tz="UTC"),
                "predicted_incidents": 1.50,
                "trend": "stable",
                "risk_level": "MEDIUM",
            },
        ]
    )
    patterns = {
        "crime_type_totals": [
            {"crime_type": "THEFT", "incident_count": 1, "share_of_total": 0.5},
            {"crime_type": "BURGLARY", "incident_count": 1, "share_of_total": 0.5},
        ],
        "weekday_totals": [
            {"weekday": "Tuesday", "incident_count": 1},
            {"weekday": "Wednesday", "incident_count": 1},
        ],
        "hour_totals": [
            {"hour": 8, "incident_count": 1},
            {"hour": 12, "incident_count": 1},
        ],
        "month_totals": [
            {"month_name": "September", "incident_count": 2},
        ],
    }
    return risk_cells, forecast, patterns


def test_dashboard_contains_summary_tables_and_responsible_use_note() -> None:
    output = StringIO()
    console = Console(file=output, force_terminal=False)
    risk_cells, forecast, patterns = sample_outputs()

    render_dashboard(
        console,
        sample_frame(),
        risk_cells,
        forecast,
        top_cells=5,
        patterns=patterns,
    )

    rendered = output.getvalue()
    assert "C R A V E" in rendered
    assert "INCIDENT RECORDS" in rendered
    assert "Leading geographic aggregates" in rendered
    assert "Daily baseline forecast" in rendered
    assert "Descriptive pattern snapshot" in rendered
    assert "Responsible interpretation" in rendered
    assert "Exploratory aggregate indicators only" in rendered


def test_dashboard_uses_color_on_interactive_terminal() -> None:
    output = StringIO()
    console = Console(file=output, force_terminal=True, color_system="truecolor")
    risk_cells, forecast, patterns = sample_outputs()

    render_dashboard(
        console,
        sample_frame(),
        risk_cells,
        forecast,
        top_cells=5,
        patterns=patterns,
    )

    assert "\x1b[" in output.getvalue()


def test_dashboard_renders_untrusted_category_text_literally() -> None:
    output = StringIO()
    console = Console(file=output, force_terminal=True, color_system="truecolor")
    risk_cells, forecast, patterns = sample_outputs()
    patterns["crime_type_totals"][0]["crime_type"] = "[bold red]UNTRUSTED[/bold red]"

    render_dashboard(
        console,
        sample_frame(),
        risk_cells,
        forecast,
        top_cells=5,
        patterns=patterns,
    )

    assert "[bold red]UNTRUSTED[/bold red]" in output.getvalue()


def test_no_color_console_has_no_ansi_sequences() -> None:
    output = StringIO()
    console = create_console(no_color=True, file=output)
    risk_cells, forecast, patterns = sample_outputs()

    render_dashboard(
        console,
        sample_frame(),
        risk_cells,
        forecast,
        top_cells=5,
        patterns=patterns,
    )

    assert "\x1b[" not in output.getvalue()
    assert "C R A V E" in output.getvalue()


def test_plain_report_is_line_oriented_without_dashboard_borders() -> None:
    output = StringIO()
    console = Console(file=output, no_color=True, force_terminal=False)
    risk_cells, forecast, patterns = sample_outputs()

    render_plain_report(
        console,
        sample_frame(),
        risk_cells,
        forecast,
        top_cells=5,
        patterns=patterns,
    )

    rendered = output.getvalue()
    assert "Incidents loaded: 2" in rendered
    assert "Daily baseline forecast" in rendered
    assert "Most represented crime categories" in rendered
    assert "╭" not in rendered
    assert "\x1b[" not in rendered


def test_status_context_is_safe_without_interactive_terminal() -> None:
    console = Console(file=StringIO(), force_terminal=False)

    with status_context(console, "Working..."):
        value = 2 + 2

    assert value == 4
