from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any


def save_json_document(
    document: dict[str, Any],
    path: str | Path,
    *,
    document_name: str = "document",
) -> Path:
    """Validate and atomically write a JSON object as UTF-8."""
    if not isinstance(document, dict):
        raise TypeError(f"{document_name} must be a dictionary.")
    try:
        serialized = json.dumps(
            document,
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"{document_name} must contain JSON-serializable finite values."
        ) from exc

    destination = Path(path).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary:
            temporary_path = temporary.name
            temporary.write(serialized)
            temporary.write("\n")
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_path, destination)
    except OSError:
        if temporary_path is not None:
            try:
                os.unlink(temporary_path)
            except FileNotFoundError:
                pass
        raise
    return destination
