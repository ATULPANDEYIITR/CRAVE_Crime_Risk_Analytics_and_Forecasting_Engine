from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .analytics import (
    build_temporal_pattern_report,
    save_temporal_pattern_report,
)
from .data import load_csv
from .features import aggregate_risk_cells
from .html_report import build_html_report, save_html_report
from .forecast import add_risk_level, create_daily_forecast
from .provenance import build_dataset_manifest, save_dataset_manifest
from .ui import create_console, render_dashboard, render_plain_report, status_context


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="crave",
        description=(
            "CRAVE: exploratory crime-pattern analysis and statistical "
            "forecasting for synthetic or appropriately authorised data."
        ),
    )
    parser.add_argument("dataset", type=Path, help="Path to a crime incident CSV file.")
    parser.add_argument(
        "--forecast-days", type=int, default=7,
        help="Number of future calendar days to forecast (1-365; default: 7).",
    )
    parser.add_argument(
        "--top-cells", type=int, default=10,
        help="Number of highest-scoring geographic cells to display (default: 10).",
    )
    parser.add_argument(
        "--grid-precision", type=int, default=2,
        help="Decimal places used to group latitude/longitude (0-6; default: 2).",
    )
    parser.add_argument(
        "--manifest-json",
        type=Path,
        default=None,
        help="Write a SHA-256 dataset provenance manifest to this JSON path.",
    )
    parser.add_argument(
        "--patterns-json",
        type=Path,
        default=None,
        help="Write aggregate crime-category weekday/hour/month summaries to JSON.",
    )
    parser.add_argument(
        "--html-report",
        type=Path,
        default=None,
        help="Write a self-contained, interactive HTML dashboard to this path.",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable terminal colours while retaining structured tables.",
    )
    parser.add_argument(
        "--plain",
        action="store_true",
        help="Use stable line-oriented output without panels, colours, or animation.",
    )
    parser.add_argument("--version", action="version", version=f"CRAVE {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not 1 <= args.forecast_days <= 365:
        parser.error("--forecast-days must be between 1 and 365.")
    if args.top_cells < 1:
        parser.error("--top-cells must be at least 1.")
    if not 0 <= args.grid_precision <= 6:
        parser.error("--grid-precision must be between 0 and 6.")
    output_paths = [
        path.expanduser().resolve()
        for path in (args.manifest_json, args.patterns_json, args.html_report)
        if path is not None
    ]
    if args.dataset.expanduser().resolve() in output_paths:
        parser.error("Report output paths must not overwrite the input dataset.")
    if len(output_paths) != len(set(output_paths)):
        parser.error("All report output paths must be different.")

    console = create_console(no_color=args.no_color, plain=args.plain)
    try:
        with status_context(console, "Reading and validating incident dataset..."):
            frame = load_csv(args.dataset)
        with status_context(console, "Computing aggregate analytics and forecast..."):
            risk_cells = aggregate_risk_cells(frame, precision=args.grid_precision)
            forecast = add_risk_level(
                create_daily_forecast(frame, days=args.forecast_days)
            )
            patterns = build_temporal_pattern_report(frame)
        manifest = None
        if args.manifest_json is not None:
            with status_context(console, "Generating dataset provenance manifest..."):
                manifest = build_dataset_manifest(args.dataset, expected_frame=frame)
                save_dataset_manifest(manifest, args.manifest_json)
        if patterns is not None and args.patterns_json is not None:
            with status_context(console, "Writing temporal pattern report..."):
                save_temporal_pattern_report(patterns, args.patterns_json)
        if args.html_report is not None:
            with status_context(console, "Building offline HTML dashboard..."):
                html_document = build_html_report(frame, risk_cells, forecast, patterns)
                save_html_report(html_document, args.html_report)
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        parser.exit(2, f"crave: error: {exc}\n")

    output_args = {
        "top_cells": args.top_cells,
        "manifest_path": args.manifest_json,
        "patterns_path": args.patterns_json,
        "html_path": args.html_report,
        "patterns": patterns,
    }
    if args.plain:
        render_plain_report(console, frame, risk_cells, forecast, **output_args)
    else:
        render_dashboard(console, frame, risk_cells, forecast, **output_args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
