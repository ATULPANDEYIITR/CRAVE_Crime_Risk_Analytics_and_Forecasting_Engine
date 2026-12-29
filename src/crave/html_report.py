from __future__ import annotations

import math
import os
import tempfile
from html import escape
from pathlib import Path
from typing import Any

import pandas as pd

from .data import validate_dataframe


def _text(value: Any) -> str:
    return escape(str(value), quote=True)


def _number(value: Any) -> float:
    parsed = float(value)
    if not math.isfinite(parsed) or parsed < 0:
        raise ValueError("HTML report values must be finite and non-negative.")
    return parsed


def _forecast_chart(forecast: pd.DataFrame) -> str:
    values = [_number(value) for value in forecast["predicted_incidents"]]
    if not values:
        return '<p class="empty-state">No forecast values are available.</p>'

    width, height, padding = 920, 250, 34
    maximum = max(max(values), 1.0)
    plot_width = width - padding * 2
    plot_height = height - padding * 2
    denominator = max(len(values) - 1, 1)
    points = []
    circles = []
    for index, value in enumerate(values):
        x = padding + plot_width * index / denominator
        y = height - padding - (value / maximum) * plot_height
        points.append(f"{x:.2f},{y:.2f}")
        date_label = pd.Timestamp(forecast.iloc[index]["date"]).strftime("%Y-%m-%d")
        circles.append(
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" '
            f'class="chart-point"><title>{_text(date_label)}: {value:.2f}</title></circle>'
        )
    return (
        '<svg class="forecast-chart" viewBox="0 0 920 250" role="img" '
        'aria-label="Line chart of baseline forecast incident counts">'
        '<defs><linearGradient id="forecast-line" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#39d0e8"/>'
        '<stop offset="100%" stop-color="#c084fc"/>'
        "</linearGradient></defs>"
        f'<line x1="{padding}" y1="{height - padding}" '
        f'x2="{width - padding}" y2="{height - padding}" class="chart-axis"/>'
        f'<line x1="{padding}" y1="{padding}" x2="{padding}" '
        f'y2="{height - padding}" class="chart-axis"/>'
        f'<polyline points="{" ".join(points)}" class="chart-line"/>'
        f'{"".join(circles)}'
        "</svg>"
    )


def _risk_rows(risk_cells: pd.DataFrame) -> str:
    rows = []
    for index, row in enumerate(risk_cells.to_dict(orient="records"), start=1):
        location = _text(row["location_cell"])
        incidents = int(row["incident_count"])
        types = int(row["unique_crime_types"])
        weekend = int(row["weekend_incidents"])
        score = _number(row["risk_score"])
        rows.append(
            "<tr>"
            f'<td data-value="{index}">{index}</td>'
            f'<td data-value="{location}"><span class="cell-id">{location}</span></td>'
            f'<td data-value="{incidents}">{incidents:,}</td>'
            f'<td data-value="{types}">{types:,}</td>'
            f'<td data-value="{weekend}">{weekend:,}</td>'
            f'<td data-value="{score:.4f}">{score:.2f}</td>'
            "</tr>"
        )
    return "".join(rows)


def _forecast_rows(forecast: pd.DataFrame) -> str:
    rows = []
    for row in forecast.to_dict(orient="records"):
        date_value = pd.Timestamp(row["date"]).strftime("%Y-%m-%d")
        count = _number(row["predicted_incidents"])
        trend = _text(row.get("trend", "not reported"))
        level = str(row.get("risk_level", "UNRATED")).upper()
        level_class = {
            "LOW": "band-low",
            "MEDIUM": "band-medium",
            "HIGH": "band-high",
        }.get(level, "band-neutral")
        rows.append(
            "<tr>"
            f"<td>{_text(date_value)}</td>"
            f'<td class="numeric">{count:.2f}</td>'
            f"<td>{trend}</td>"
            f'<td><span class="band {level_class}">{_text(level)}</span></td>'
            "</tr>"
        )
    return "".join(rows)


def _category_bars(patterns: dict[str, Any]) -> str:
    categories = patterns.get("crime_type_totals", [])
    if not categories:
        return '<p class="empty-state">No category totals are available.</p>'
    parts = []
    for item in categories[:12]:
        count = int(item["incident_count"])
        share = min(max(_number(item["share_of_total"]) * 100, 0.0), 100.0)
        label = _text(item["crime_type"])
        parts.append(
            '<div class="category-row">'
            '<div class="category-meta">'
            f"<span>{label}</span><strong>{count:,} · {share:.1f}%</strong>"
            "</div>"
            '<div class="bar-track" role="progressbar" '
            f'aria-label="{label} share of records" aria-valuemin="0" '
            f'aria-valuemax="100" aria-valuenow="{share:.1f}">'
            f'<span class="bar-fill" style="width:{share:.2f}%"></span>'
            "</div></div>"
        )
    return "".join(parts)


def build_html_report(
    frame: pd.DataFrame,
    risk_cells: pd.DataFrame,
    forecast: pd.DataFrame,
    patterns: dict[str, Any],
    *,
    title: str = "CRAVE Analytics Dashboard",
) -> str:
    """Build a self-contained, offline HTML dashboard from aggregate outputs."""
    validate_dataframe(frame)
    if risk_cells.empty:
        raise ValueError("HTML report requires aggregate geographic cells.")
    if forecast.empty:
        raise ValueError("HTML report requires at least one forecast row.")

    timestamps = pd.to_datetime(frame["timestamp"], errors="coerce", utc=True)
    if timestamps.isna().any():
        raise ValueError("HTML report timestamps must be valid.")
    start = timestamps.min().strftime("%Y-%m-%d")
    end = timestamps.max().strftime("%Y-%m-%d")
    incident_count = len(frame)
    cell_count = len(risk_cells)
    category_count = int(frame["crime_type"].nunique())
    day_count = int(
        (timestamps.max().floor("D") - timestamps.min().floor("D")).days + 1
    )

    title_text = _text(title)
    risk_rows = _risk_rows(risk_cells.head(50))
    forecast_rows = _forecast_rows(forecast)
    category_bars = _category_bars(patterns)
    forecast_chart = _forecast_chart(forecast)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src 'none'; connect-src 'none'; font-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="color-scheme" content="dark">
<title>{title_text}</title>
<style>
:root {{
  color-scheme: dark;
  --bg: #07111f;
  --panel: #101d31;
  --line: #243851;
  --text: #e8f1fa;
  --muted: #91a7bc;
  --cyan: #39d0e8;
  --purple: #c084fc;
  --green: #5ee0a0;
  --yellow: #f4c96b;
  --red: #ff7885;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  min-height: 100vh;
  color: var(--text);
  background:
    radial-gradient(circle at 8% 0%, rgba(57,208,232,.14), transparent 32rem),
    radial-gradient(circle at 100% 12%, rgba(192,132,252,.12), transparent 30rem),
    var(--bg);
  font: 15px/1.55 Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
}}
main {{ width: min(1220px, calc(100% - 40px)); margin: 0 auto; padding: 38px 0 64px; }}
.eyebrow {{ color: var(--cyan); font-size: .76rem; font-weight: 800; letter-spacing: .18em; text-transform: uppercase; }}
.hero {{ display:flex; align-items:flex-end; justify-content:space-between; gap:24px; margin-bottom:28px; }}
h1 {{ font-size: clamp(2rem, 5vw, 3.5rem); line-height:1.03; letter-spacing:-.045em; margin:10px 0; }}
.subtitle {{ color:var(--muted); margin:0; }}
.status-chip {{ border:1px solid rgba(94,224,160,.4); background:rgba(94,224,160,.09); color:var(--green); border-radius:999px; padding:8px 13px; font-size:.8rem; white-space:nowrap; }}
.grid {{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:14px; margin:24px 0; }}
.card,.panel {{ background:linear-gradient(145deg,rgba(20,36,59,.96),rgba(12,25,43,.96)); border:1px solid var(--line); border-radius:18px; box-shadow:0 18px 50px rgba(0,0,0,.18); }}
.card {{ padding:19px 20px; }}
.card-label {{ display:block; color:var(--muted); font-size:.76rem; font-weight:700; letter-spacing:.09em; text-transform:uppercase; }}
.card-value {{ display:block; margin-top:8px; font-size:2rem; font-weight:850; letter-spacing:-.04em; }}
.card:nth-child(1) .card-value {{ color:var(--cyan); }}
.card:nth-child(2) .card-value {{ color:var(--purple); }}
.card:nth-child(3) .card-value {{ color:var(--green); }}
.card:nth-child(4) .card-value {{ color:var(--yellow); }}
.panel {{ padding:22px; margin:18px 0; }}
.panel-head {{ display:flex; justify-content:space-between; align-items:center; gap:16px; margin-bottom:16px; }}
h2 {{ margin:0; font-size:1.1rem; letter-spacing:-.02em; }}
.panel-note {{ color:var(--muted); font-size:.82rem; }}
.two-col {{ display:grid; grid-template-columns:minmax(0,1.35fr) minmax(280px,.85fr); gap:18px; }}
.toolbar {{ display:flex; gap:10px; margin:10px 0 14px; }}
input[type="search"] {{ width:min(100%,360px); border:1px solid var(--line); border-radius:10px; background:#091729; padding:11px 13px; color:var(--text); outline:none; }}
input[type="search"]:focus {{ border-color:var(--cyan); box-shadow:0 0 0 3px rgba(57,208,232,.13); }}
.table-wrap {{ overflow-x:auto; border-radius:12px; }}
table {{ border-collapse:collapse; width:100%; min-width:610px; font-size:.88rem; }}
th {{ text-align:left; color:var(--muted); font-size:.72rem; text-transform:uppercase; letter-spacing:.07em; white-space:nowrap; }}
th,td {{ border-bottom:1px solid rgba(36,56,81,.72); padding:12px 10px; }}
td {{ color:#d8e4ef; }}
tbody tr:hover {{ background:rgba(57,208,232,.055); }}
.sort-button {{ appearance:none; border:0; padding:0; background:none; color:inherit; font:inherit; font-weight:800; letter-spacing:inherit; text-transform:inherit; cursor:pointer; }}
.sort-button:hover,.sort-button:focus-visible {{ color:var(--cyan); outline:none; }}
.numeric {{ text-align:right; font-variant-numeric:tabular-nums; }}
.cell-id {{ color:#b9e9f4; font-family:ui-monospace,Consolas,monospace; }}
.forecast-chart {{ display:block; width:100%; height:auto; margin:4px 0 10px; overflow:visible; }}
.chart-axis {{ stroke:#405571; stroke-width:1.5; }}
.chart-line {{ fill:none; stroke:url(#forecast-line); stroke-width:4; stroke-linecap:round; stroke-linejoin:round; }}
.chart-point {{ fill:#07111f; stroke:var(--cyan); stroke-width:3; }}
.band {{ display:inline-block; padding:4px 9px; border-radius:999px; font-size:.72rem; font-weight:800; }}
.band-low {{ color:var(--green); background:rgba(94,224,160,.12); }}
.band-medium {{ color:var(--yellow); background:rgba(244,201,107,.12); }}
.band-high {{ color:var(--red); background:rgba(255,120,133,.12); }}
.band-neutral {{ color:var(--muted); background:rgba(145,167,188,.12); }}
.category-row {{ margin:15px 0; }}
.category-meta {{ display:flex; justify-content:space-between; gap:12px; margin-bottom:7px; font-size:.86rem; }}
.category-meta strong {{ color:var(--muted); font-variant-numeric:tabular-nums; }}
.bar-track {{ height:9px; overflow:hidden; background:#091729; border-radius:999px; }}
.bar-fill {{ display:block; height:100%; border-radius:999px; background:linear-gradient(90deg,var(--cyan),var(--purple)); }}
.responsible {{ border-color:rgba(244,201,107,.35); background:rgba(244,201,107,.055); }}
.responsible p {{ color:#d4dce5; margin:8px 0 0; }}
.footer {{ text-align:center; color:var(--muted); font-size:.78rem; padding:16px 0; }}
.empty-state {{ color:var(--muted); }}
.visually-hidden {{ position:absolute; width:1px; height:1px; padding:0; margin:-1px; overflow:hidden; clip:rect(0,0,0,0); white-space:nowrap; border:0; }}
[hidden] {{ display:none !important; }}
@media (max-width:860px) {{
  .grid {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
  .two-col {{ grid-template-columns:1fr; }}
  .hero {{ align-items:flex-start; flex-direction:column; }}
}}
@media (max-width:480px) {{
  main {{ width:calc(100% - 24px); padding-top:24px; }}
  .grid {{ gap:9px; }}
  .card {{ padding:14px; }}
  .card-value {{ font-size:1.55rem; }}
  .panel {{ padding:15px; }}
}}
@media (prefers-reduced-motion: no-preference) {{
  .card,.panel {{ animation:rise-in .45s ease both; }}
  .card:nth-child(2) {{ animation-delay:.04s; }}
  .card:nth-child(3) {{ animation-delay:.08s; }}
  .card:nth-child(4) {{ animation-delay:.12s; }}
  @keyframes rise-in {{ from {{ opacity:0; transform:translateY(8px); }} to {{ opacity:1; transform:translateY(0); }} }}
}}
</style>
</head>
<body>
<main>
  <header class="hero">
    <div>
      <div class="eyebrow">CRAVE · Research workspace</div>
      <h1>Crime Pattern<br><span style="color:var(--cyan)">Analytics</span></h1>
      <p class="subtitle">UTC-normalized aggregate analysis · {_text(start)} to {_text(end)}</p>
    </div>
    <div class="status-chip">● Offline report · No external assets</div>
  </header>
  <section class="grid" aria-label="Dataset summary">
    <article class="card"><span class="card-label">Incident records</span><strong class="card-value">{incident_count:,}</strong></article>
    <article class="card"><span class="card-label">Aggregate cells</span><strong class="card-value">{cell_count:,}</strong></article>
    <article class="card"><span class="card-label">Crime categories</span><strong class="card-value">{category_count:,}</strong></article>
    <article class="card"><span class="card-label">Calendar coverage</span><strong class="card-value">{day_count:,}d</strong></article>
  </section>
  <section class="panel" aria-labelledby="spatial-title">
    <div class="panel-head">
      <div><h2 id="spatial-title">Geographic aggregates</h2><div class="panel-note">Rounded cells · Heuristic score · Aggregate counts only</div></div>
      <span class="panel-note">Top {min(len(risk_cells), 50)} cells</span>
    </div>
    <div class="toolbar">
      <label class="visually-hidden" for="cell-filter">Filter aggregate cells</label>
      <input id="cell-filter" type="search" placeholder="Filter by aggregate cell…" autocomplete="off">
    </div>
    <div class="table-wrap">
      <table id="cell-table">
        <thead><tr>
          <th><button class="sort-button" data-column="0" data-type="number" type="button">Rank ↕</button></th>
          <th><button class="sort-button" data-column="1" data-type="text" type="button">Aggregate cell ↕</button></th>
          <th><button class="sort-button" data-column="2" data-type="number" type="button">Incidents ↕</button></th>
          <th><button class="sort-button" data-column="3" data-type="number" type="button">Types ↕</button></th>
          <th><button class="sort-button" data-column="4" data-type="number" type="button">Weekend ↕</button></th>
          <th><button class="sort-button" data-column="5" data-type="number" type="button">Heuristic score ↕</button></th>
        </tr></thead>
        <tbody>{risk_rows}</tbody>
      </table>
    </div>
    <p class="panel-note" id="cell-result-count" aria-live="polite">Showing {min(len(risk_cells), 50)} aggregate cells.</p>
  </section>
  <section class="two-col">
    <article class="panel">
      <div class="panel-head"><div><h2>Forecast outlook</h2><div class="panel-note">Simple daily trend baseline · Not operationally validated</div></div></div>
      {forecast_chart}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Date</th><th>Expected</th><th>Trend</th><th>Relative band</th></tr></thead>
          <tbody>{forecast_rows}</tbody>
        </table>
      </div>
    </article>
    <article class="panel">
      <div class="panel-head"><div><h2>Category composition</h2><div class="panel-note">Share of supplied records</div></div></div>
      {category_bars}
    </article>
  </section>
  <section class="panel responsible" aria-labelledby="responsible-title">
    <h2 id="responsible-title">Responsible interpretation</h2>
    <p>These indicators are exploratory aggregates. Geographic scores are heuristics, forecast bands are relative labels, and historical category patterns do not establish causation or individual risk. This report is not a basis for enforcement, surveillance, or consequential decisions about individuals.</p>
  </section>
  <footer class="footer">CRAVE · Crime Risk Analytics and Forecasting Engine · Self-contained HTML · No network requests</footer>
</main>
<script>
(() => {{
  const table = document.querySelector("#cell-table");
  const body = table.querySelector("tbody");
  const filter = document.querySelector("#cell-filter");
  const count = document.querySelector("#cell-result-count");
  filter.addEventListener("input", () => {{
    const query = filter.value.trim().toLocaleLowerCase();
    let visible = 0;
    for (const row of body.rows) {{
      const matches = row.textContent.toLocaleLowerCase().includes(query);
      row.hidden = !matches;
      if (matches) visible += 1;
    }}
    count.textContent = "Showing " + visible + " of " + body.rows.length + " aggregate cells.";
  }});
  for (const button of table.querySelectorAll("[data-column]")) {{
    button.addEventListener("click", () => {{
      const column = Number(button.dataset.column);
      const numeric = button.dataset.type === "number";
      const ascending = button.dataset.direction !== "asc";
      const rows = Array.from(body.rows);
      rows.sort((left, right) => {{
        const a = left.cells[column].dataset.value ?? left.cells[column].textContent.trim();
        const b = right.cells[column].dataset.value ?? right.cells[column].textContent.trim();
        if (numeric) return (Number(a) - Number(b)) * (ascending ? 1 : -1);
        return a.localeCompare(b) * (ascending ? 1 : -1);
      }});
      for (const row of rows) body.append(row);
      button.dataset.direction = ascending ? "asc" : "desc";
      button.setAttribute("aria-sort", ascending ? "ascending" : "descending");
    }});
  }}
}})();
</script>
</body>
</html>
"""


def save_html_report(document: str, path: str | Path) -> Path:
    """Atomically save a standalone UTF-8 HTML report."""
    if not isinstance(document, str) or not document.lstrip().lower().startswith(
        "<!doctype html>"
    ):
        raise ValueError("document must be a complete HTML document.")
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
            temporary.write(document)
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
