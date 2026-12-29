from __future__ import annotations

from contextlib import nullcontext
from pathlib import Path
from typing import Any, TextIO

import pandas as pd
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text


def create_console(
    *, no_color: bool = False, plain: bool = False, file: TextIO | None = None
) -> Console:
    """Create a consistent terminal renderer with an accessible no-colour mode."""
    return Console(
        file=file,
        no_color=no_color or plain,
        force_terminal=False if plain else None,
        highlight=False,
        soft_wrap=True,
    )


def status_context(console: Console, message: str):
    """Show an animated status only on an interactive terminal."""
    if console.is_terminal:
        return console.status(message, spinner="dots", spinner_style="bold cyan")
    return nullcontext()


def _safe_text(value: Any, style: str | None = None) -> Text:
    """Render dataset-derived strings literally instead of interpreting markup."""
    return Text(str(value), style=style)


def _count(value: Any) -> str:
    return f"{int(value):,}"


def render_plain_report(
    console: Console,
    frame: pd.DataFrame,
    risk_cells: pd.DataFrame,
    forecast: pd.DataFrame,
    *,
    top_cells: int,
    manifest_path: Path | None = None,
    patterns_path: Path | None = None,
    html_path: Path | None = None,
    patterns: dict[str, Any] | None = None,
) -> None:
    """Render the stable, line-oriented output for scripts and accessibility."""
    console.print("CRAVE | Crime Risk Analytics and Forecasting Engine")
    console.print("=" * 64)
    console.print(f"Incidents loaded: {len(frame):,}")
    console.print(f"Unique geographic cells: {len(risk_cells):,}")
    console.print(
        "Data period (UTC): "
        f"{frame['timestamp'].min()} to {frame['timestamp'].max()}"
    )
    console.print("\nTop geographic cells (heuristic score; not an individual risk score)")
    console.print("-" * 64)
    console.print(risk_cells.head(top_cells).to_string(index=False))
    console.print("\nDaily baseline forecast (exploratory, not operationally validated)")
    console.print("-" * 64)
    console.print(forecast.to_string(index=False))
    if patterns is not None:
        console.print("\nMost represented crime categories")
        for row in patterns["crime_type_totals"][:5]:
            console.print(
                Text(
                    f"- {row['crime_type']}: {_count(row['incident_count'])} "
                    f"({_count(round(row['share_of_total'] * 100))}%)"
                )
            )
    if manifest_path is not None:
        console.print(Text(f"Dataset provenance manifest written to: {manifest_path}"))
    if patterns_path is not None:
        console.print(Text(f"Aggregate temporal pattern report written to: {patterns_path}"))
    if html_path is not None:
        console.print(Text(f"Standalone HTML dashboard written to: {html_path}"))
    console.print("\nAnalysis complete. Interpret results only within the documented limits.")


def _summary_panel(
    frame: pd.DataFrame,
    risk_cells: pd.DataFrame,
) -> Table:
    summary = Table.grid(expand=True, padding=(0, 1))
    summary.add_column(ratio=1)
    summary.add_column(ratio=1)
    summary.add_column(ratio=1)
    metrics = (
        ("INCIDENT RECORDS", _count(len(frame)), "cyan"),
        ("AGGREGATE CELLS", _count(len(risk_cells)), "magenta"),
        ("CRIME CATEGORIES", _count(frame["crime_type"].nunique()), "green"),
    )
    cards = [
        Panel(
            Text(value, style=f"bold bright_{colour}", justify="center"),
            title=Text(label, style="bold"),
            border_style=f"bright_{colour}",
            box=box.ROUNDED,
            padding=(1, 2),
        )
        for label, value, colour in metrics
    ]
    summary.add_row(*cards)
    return summary


def _risk_table(risk_cells: pd.DataFrame, top_cells: int) -> Table:
    table = Table(
        title="Leading geographic aggregates",
        title_style="bold bright_cyan",
        box=box.ROUNDED,
        header_style="bold cyan",
        show_lines=False,
        expand=True,
    )
    table.add_column("#", justify="right", style="dim", width=4)
    table.add_column("Aggregate cell", min_width=16)
    table.add_column("Incidents", justify="right")
    table.add_column("Types", justify="right")
    table.add_column("Weekend", justify="right")
    table.add_column("Heuristic score", justify="right", style="bold magenta")
    for index, row in enumerate(
        risk_cells.head(top_cells).to_dict(orient="records"), start=1
    ):
        table.add_row(
            str(index),
            _safe_text(row["location_cell"]),
            _count(row["incident_count"]),
            _count(row["unique_crime_types"]),
            _count(row["weekend_incidents"]),
            f"{float(row['risk_score']):.2f}",
        )
    return table


def _forecast_table(forecast: pd.DataFrame) -> Table:
    table = Table(
        title="Daily baseline forecast",
        title_style="bold bright_cyan",
        box=box.ROUNDED,
        header_style="bold cyan",
        expand=True,
    )
    table.add_column("Date", min_width=12)
    table.add_column("Expected incidents", justify="right")
    table.add_column("Trend")
    table.add_column("Relative band")
    for row in forecast.to_dict(orient="records"):
        level = str(row.get("risk_level", "UNRATED"))
        style = {
            "LOW": "green",
            "MEDIUM": "yellow",
            "HIGH": "red",
        }.get(level, "white")
        date_value = pd.Timestamp(row["date"]).strftime("%Y-%m-%d")
        table.add_row(
            date_value,
            f"{float(row['predicted_incidents']):,.2f}",
            _safe_text(row.get("trend", "not reported")),
            _safe_text(level, style=f"bold {style}"),
        )
    return table


def _pattern_panel(patterns: dict[str, Any]) -> Panel:
    categories = patterns.get("crime_type_totals", [])
    weekdays = patterns.get("weekday_totals", [])
    hours = patterns.get("hour_totals", [])
    months = patterns.get("month_totals", [])

    highlights: list[Text] = []
    if categories:
        top = categories[:3]
        category_line = Text("Top recorded categories: ", style="bold")
        for index, row in enumerate(top):
            if index:
                category_line.append("  •  ")
            category_line.append(str(row["crime_type"]), style="bright_magenta")
            category_line.append(f" ({_count(row['incident_count'])})")
        highlights.append(category_line)
    if weekdays:
        busiest = max(weekdays, key=lambda row: row["incident_count"])
        highlights.append(
            Text(
                f"Most represented weekday: {busiest['weekday']} "
                f"({_count(busiest['incident_count'])} records)",
                style="cyan",
            )
        )
    if hours:
        busiest_hour = max(hours, key=lambda row: row["incident_count"])
        highlights.append(
            Text(
                f"Most represented hour: {int(busiest_hour['hour']):02d}:00 "
                f"({_count(busiest_hour['incident_count'])} records)",
                style="cyan",
            )
        )
    if months:
        busiest_month = max(months, key=lambda row: row["incident_count"])
        highlights.append(
            Text(
                f"Most represented month: {busiest_month['month_name']} "
                f"({_count(busiest_month['incident_count'])} records)",
                style="cyan",
            )
        )
    body = Table.grid(padding=(0, 1))
    body.add_column()
    for item in highlights:
        body.add_row(item)
    return Panel(
        body,
        title="Descriptive pattern snapshot",
        title_align="left",
        border_style="bright_magenta",
        box=box.ROUNDED,
    )


def render_dashboard(
    console: Console,
    frame: pd.DataFrame,
    risk_cells: pd.DataFrame,
    forecast: pd.DataFrame,
    *,
    top_cells: int,
    manifest_path: Path | None = None,
    patterns_path: Path | None = None,
    patterns: dict[str, Any] | None = None,
) -> None:
    """Render CRAVE's colourful terminal dashboard using aggregate data only."""
    console.print()
    console.print(
        Panel.fit(
            Text(
                "C R A V E  |  CRIME PATTERN ANALYTICS",
                style="bold bright_cyan",
                justify="center",
            ),
            subtitle=Text(
                "Research workspace  •  UTC-normalized  •  Aggregate analysis",
                style="dim",
            ),
            border_style="bright_cyan",
            box=box.DOUBLE,
            padding=(1, 2),
        )
    )
    console.print(_summary_panel(frame, risk_cells))
    console.print(
        Text(
            "Data period (UTC): "
            f"{frame['timestamp'].min()} to {frame['timestamp'].max()}",
            style="dim",
        )
    )
    console.print()
    console.print(_risk_table(risk_cells, top_cells))
    console.print()
    console.print(
        Panel(
            _forecast_table(forecast),
            title="Forecast outlook",
            border_style="bright_blue",
            box=box.ROUNDED,
        )
    )
    if patterns is not None:
        console.print(_pattern_panel(patterns))
    output_paths = []
    if manifest_path is not None:
        output_paths.append(("Provenance manifest", manifest_path))
    if patterns_path is not None:
        output_paths.append(("Temporal pattern report", patterns_path))
    if html_path is not None:
        output_paths.append(("Interactive HTML dashboard", html_path))
    if output_paths:
        files = Table(box=box.SIMPLE, show_header=False, expand=True)
        files.add_column("Artifact", style="bold")
        files.add_column("Saved to")
        for label, path in output_paths:
            files.add_row(label, _safe_text(path))
        console.print(Panel(files, title="Generated artifacts", border_style="green"))
    console.print(
        Panel(
            Text(
                "Exploratory aggregate indicators only. Scores are heuristics, "
                "forecast bands are relative, and descriptive patterns do not "
                "establish causation or individual risk.",
                style="bold yellow",
                justify="left",
            ),
            title="Responsible interpretation",
            border_style="yellow",
            box=box.ROUNDED,
        )
    )
    console.print(Text("Analysis complete.", style="bold bright_green"))
