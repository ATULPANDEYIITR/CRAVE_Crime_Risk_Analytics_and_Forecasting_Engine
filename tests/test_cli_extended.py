from __future__ import annotations

import json
from datetime import timedelta

import pandas as pd

from crave.cli import main
from crave.data import save_csv


def sample_frame(days: int = 24) -> pd.DataFrame:
    rows = []
    start = pd.Timestamp("2026-05-01", tz="UTC")
    for day in range(days):
        for event in range(1 + day % 2):
            rows.append(
                {
                    "incident_id": f"CLI-{len(rows) + 1:04d}",
                    "timestamp": start + timedelta(days=day, hours=10 + event),
                    "latitude": 26.8 + (day % 4) / 100,
                    "longitude": 80.8 + (day % 3) / 100,
                    "crime_type": "THEFT" if event == 0 else "ASSAULT",
                }
            )
    return pd.DataFrame(rows)


def test_cli_runs_backtest_and_writes_profile_json(tmp_path, capsys) -> None:
    dataset = tmp_path / "incidents.csv"
    profile_path = tmp_path / "reports" / "profile.json"
    save_csv(sample_frame(), dataset)

    exit_code = main(
        [
            str(dataset),
            "--backtest-horizon",
            "3",
            "--backtest-min-train-days",
            "10",
            "--profile-json",
            str(profile_path),
        ]
    )

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "Chronological walk-forward backtest" in output
    assert "last_day" in output
    assert "mean_14_day" in output
    assert "Aggregate dataset profile written" in output
    assert json.loads(profile_path.read_text(encoding="utf-8"))["row_count"] == len(
        sample_frame()
    )


def test_cli_rejects_backtest_options_without_horizon() -> None:
    import pytest

    with pytest.raises(SystemExit) as error:
        main(["incidents.csv", "--backtest-step-days", "2"])
    assert error.value.code == 2


def test_cli_prevents_profile_from_overwriting_dataset(tmp_path) -> None:
    import pytest

    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)
    with pytest.raises(SystemExit) as error:
        main([str(dataset), "--profile-json", str(dataset)])
    assert error.value.code == 2
