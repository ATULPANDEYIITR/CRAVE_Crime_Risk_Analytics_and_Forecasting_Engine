from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd
import pytest

from crave.cli import main
from crave.data import save_csv


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "incident_id": "CLI-ANALYTICS-01",
                "timestamp": datetime(2026, 8, 1, 10, tzinfo=timezone.utc),
                "latitude": 26.85,
                "longitude": 80.95,
                "crime_type": "THEFT",
            },
            {
                "incident_id": "CLI-ANALYTICS-02",
                "timestamp": datetime(2026, 8, 2, 11, tzinfo=timezone.utc),
                "latitude": 26.86,
                "longitude": 80.96,
                "crime_type": "BURGLARY",
            },
        ]
    )


def test_cli_exports_temporal_pattern_report(tmp_path, capsys) -> None:
    dataset = tmp_path / "incidents.csv"
    destination = tmp_path / "patterns.json"
    save_csv(sample_frame(), dataset)

    result = main([str(dataset), "--patterns-json", str(destination), "--plain"])

    output = capsys.readouterr().out
    report = json.loads(destination.read_text(encoding="utf-8"))

    assert result == 0
    assert "Aggregate temporal pattern report written to" in output
    assert report["record_count"] == 2
    assert report["crime_type_totals"][0]["crime_type"] == "BURGLARY"


def test_cli_prevents_pattern_report_overwriting_dataset(tmp_path) -> None:
    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)

    with pytest.raises(SystemExit) as error:
        main([str(dataset), "--patterns-json", str(dataset)])

    assert error.value.code == 2


def test_cli_prevents_manifest_and_pattern_outputs_colliding(tmp_path) -> None:
    dataset = tmp_path / "incidents.csv"
    destination = tmp_path / "report.json"
    save_csv(sample_frame(), dataset)

    with pytest.raises(SystemExit) as error:
        main([
            str(dataset),
            "--manifest-json",
            str(destination),
            "--patterns-json",
            str(destination),
        ])

    assert error.value.code == 2
