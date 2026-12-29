from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from crave.cli import main
from crave.data import save_csv


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "incident_id": "UI-CLI-01",
                "timestamp": datetime(2026, 9, 1, 8, tzinfo=timezone.utc),
                "latitude": 26.85,
                "longitude": 80.95,
                "crime_type": "THEFT",
            },
            {
                "incident_id": "UI-CLI-02",
                "timestamp": datetime(2026, 9, 2, 12, tzinfo=timezone.utc),
                "latitude": 26.86,
                "longitude": 80.96,
                "crime_type": "BURGLARY",
            },
        ]
    )


def test_cli_plain_mode_preserves_line_oriented_output(tmp_path, capsys) -> None:
    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)

    assert main([str(dataset), "--plain"]) == 0
    output = capsys.readouterr().out

    assert "CRAVE | Crime Risk Analytics" in output
    assert "Incidents loaded: 2" in output
    assert "Daily baseline forecast" in output
    assert "╭" not in output


def test_cli_no_color_mode_keeps_structured_dashboard(tmp_path, capsys) -> None:
    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)

    assert main([str(dataset), "--no-color"]) == 0
    output = capsys.readouterr().out

    assert "C R A V E" in output
    assert "Leading geographic aggregates" in output
    assert "\\x1b[" not in output


def test_cli_dashboard_always_shows_pattern_summary(tmp_path, capsys) -> None:
    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)

    assert main([str(dataset)]) == 0
    output = capsys.readouterr().out

    assert "Descriptive pattern snapshot" in output
    assert "Most represented weekday" in output
