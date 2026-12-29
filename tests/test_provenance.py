from __future__ import annotations

import hashlib
import json

import pandas as pd
import pytest

from crave.cli import main
from crave.data import load_csv, save_csv
from crave.provenance import build_dataset_manifest, save_dataset_manifest


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "incident_id": "LOCAL-001",
                "timestamp": "2026-06-01T10:00:00Z",
                "latitude": 26.85,
                "longitude": 80.95,
                "crime_type": "THEFT",
            },
            {
                "incident_id": "LOCAL-002",
                "timestamp": "2026-06-03T12:30:00+00:00",
                "latitude": 26.86,
                "longitude": 80.96,
                "crime_type": "BURGLARY",
            },
        ]
    )


def test_manifest_fingerprints_exact_csv_bytes_and_captures_schema(tmp_path) -> None:
    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)

    manifest = build_dataset_manifest(dataset)

    assert manifest["manifest_version"] == 1
    assert manifest["artifact"]["sha256"] == hashlib.sha256(
        dataset.read_bytes()
    ).hexdigest()
    assert manifest["artifact"]["size_bytes"] == dataset.stat().st_size
    assert manifest["dataset"]["record_count"] == 2
    assert manifest["dataset"]["columns"] == [
        "incident_id",
        "timestamp",
        "latitude",
        "longitude",
        "crime_type",
    ]
    assert len(manifest["dataset"]["schema_sha256"]) == 64
    assert manifest["dataset"]["time_range_utc"]["start"].startswith(
        "2026-06-01"
    )
    assert manifest["environment"]["pandas_version"] == pd.__version__


def test_manifest_is_repeatable_and_does_not_expose_paths_or_identifiers(
    tmp_path,
) -> None:
    dataset = tmp_path / "private-name-incidents.csv"
    save_csv(sample_frame(), dataset)

    first = build_dataset_manifest(dataset)
    second = build_dataset_manifest(dataset)
    serialized = json.dumps(first)

    assert first == second
    assert str(dataset) not in serialized
    assert "LOCAL-001" not in serialized
    assert "LOCAL-002" not in serialized
    assert first["privacy"] == {
        "includes_incident_identifiers": False,
        "includes_row_level_records": False,
        "includes_source_file_path": False,
    }


def test_manifest_changes_when_source_bytes_change(tmp_path) -> None:
    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)
    first_digest = build_dataset_manifest(dataset)["artifact"]["sha256"]

    dataset.write_text(dataset.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    second_digest = build_dataset_manifest(dataset)["artifact"]["sha256"]

    assert first_digest != second_digest


def test_manifest_rejects_missing_source_file(tmp_path) -> None:
    with pytest.raises(FileNotFoundError, match="Dataset file not found"):
        build_dataset_manifest(tmp_path / "missing.csv")


def test_manifest_detects_source_mutation_during_generation(
    tmp_path, monkeypatch
) -> None:
    import crave.provenance as provenance

    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)
    original_loader = provenance.load_csv

    def mutate_after_load(path):
        frame = original_loader(path)
        dataset.write_text(dataset.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        return frame

    monkeypatch.setattr(provenance, "load_csv", mutate_after_load)
    with pytest.raises(RuntimeError, match="Dataset changed"):
        build_dataset_manifest(dataset)


def test_manifest_writer_is_atomic_and_round_trips_json(tmp_path) -> None:
    manifest = {"manifest_version": 1, "values": [1, 2, 3]}
    destination = tmp_path / "nested" / "manifest.json"

    returned = save_dataset_manifest(manifest, destination)

    assert json.loads(returned.read_text(encoding="utf-8")) == manifest
    assert not list(destination.parent.glob("*.tmp"))


def test_manifest_writer_rejects_non_finite_json_values(tmp_path) -> None:
    with pytest.raises(ValueError, match="JSON-serializable finite values"):
        save_dataset_manifest({"invalid": float("nan")}, tmp_path / "manifest.json")


def test_cli_writes_manifest_and_reports_its_destination(tmp_path, capsys) -> None:
    dataset = tmp_path / "incidents.csv"
    destination = tmp_path / "reports" / "manifest.json"
    save_csv(sample_frame(), dataset)

    exit_code = main([str(dataset), "--manifest-json", str(destination), "--plain"])
    output = capsys.readouterr().out

    assert exit_code == 0
    assert "Dataset provenance manifest written to" in output
    assert json.loads(destination.read_text(encoding="utf-8"))["dataset"][
        "record_count"
    ] == 2


def test_cli_prevents_manifest_from_overwriting_dataset(tmp_path) -> None:
    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)

    with pytest.raises(SystemExit) as error:
        main([str(dataset), "--manifest-json", str(dataset)])

    assert error.value.code == 2


def test_manifest_rejects_source_changed_after_analysis_load(tmp_path) -> None:
    dataset = tmp_path / "incidents.csv"
    save_csv(sample_frame(), dataset)
    analysed_frame = load_csv(dataset)

    dataset.write_text(
        dataset.read_text(encoding="utf-8")
        + "LOCAL-003,2026-06-04T12:30:00Z,26.87,80.97,THEFT\n",
        encoding="utf-8",
    )

    with pytest.raises(RuntimeError, match="no longer matches"):
        build_dataset_manifest(dataset, expected_frame=analysed_frame)
