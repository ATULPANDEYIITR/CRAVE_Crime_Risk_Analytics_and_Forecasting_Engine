from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .data import load_csv
from .features import aggregate_risk_cells
from .forecast import add_risk_level, create_daily_forecast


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

    try:
        frame = load_csv(args.dataset)
        risk_cells = aggregate_risk_cells(frame, precision=args.grid_precision)
        forecast = add_risk_level(
            create_daily_forecast(frame, days=args.forecast_days)
        )
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(2, f"crave: error: {exc}\n")

    print("CRAVE | Crime Risk Analytics and Forecasting Engine")
    print("=" * 64)
    print(f"Incidents loaded: {len(frame):,}")
    print(f"Unique geographic cells: {len(risk_cells):,}")
    print(
        "Data period (UTC): "
        f"{frame['timestamp'].min()} to {frame['timestamp'].max()}"
    )
    print("\nTop geographic cells (heuristic score; not an individual risk score)")
    print("-" * 64)
    print(risk_cells.head(args.top_cells).to_string(index=False))
    print("\nDaily baseline forecast (exploratory, not operationally validated)")
    print("-" * 64)
    print(forecast.to_string(index=False))
    print("\nAnalysis complete. Interpret results only within the documented limits.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
