from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd
import pytest

from crave.cli import main
from crave.data import save_csv


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "incident_id": "HTML-CLI-01",
                "timestamp": datetime(2026, 10, 1, 8, tzinfo=timezone.utc),
                "latitude": 26.85,
                "longitude": 80.95,
                "crime_type": "THEFT",
            },
            {
                "incident_id": "HTML-CLI-02",
                "timestamp": datetime(2026, 10, 2, 12, tzinfo=timezone.utc),
                "latitude": 26.86,
                "longitude": 80.96,
                "crime_type": "BURGLARY",
            },
        ]
    )


def test_cli_exports_standalone_html_dashboard(tmp_path, capsys) -> None:
    dataset = tmp_path / "incidents.csv"
    destination = tmp_path / "reports" / "crave.html"
    save_csv(sample_frame(), dataset)

    result = main([str(dataset), "--html-report", str(destination), "--plain"])
    output = capsys.readouterr().out
    html = destination.read_text(encoding="utf-8")

    assert result == 0
    assert "Standalone HTML dashboard written to" in output
    assert "Crime Pattern" in html
    assert "Geographic aggregates" in html
    assert 'id="cell-filter"' in html


def test_cli_prevents_html_report_overwriting_dataset(tmp_path) -> None:
    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)

    with pytest.raises(SystemExit) as error:
        main([str(dataset), "--html-report", str(dataset)])

    assert error.value.code == 2


def test_cli_prevents_html_and_json_outputs_colliding(tmp_path) -> None:
    dataset = tmp_path / "incidents.csv"
    destination = tmp_path / "report.json"
    save_csv(sample_frame(), dataset)

    with pytest.raises(SystemExit) as error:
        main([
            str(dataset),
            "--manifest-json",
            str(destination),
            "--html-report",
            str(destination),
        ])

    assert error.value.code == 2
