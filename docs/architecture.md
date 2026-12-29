# CRAVE architecture

## Runtime flow

1. The CLI accepts a CSV path and validates the incident schema.
2. The data layer checks identifiers, timestamps, numeric coordinates, coordinate bounds, and crime labels. Parsed timestamps are normalised to UTC.
3. The feature layer derives calendar features and rounded latitude/longitude cells.
4. The aggregation layer produces one row per cell, counts incidents and crime-type diversity, and calculates a transparent heuristic score.
5. The forecasting layer fills missing historical calendar days with zero counts, fits a simple trend to recent daily counts, and projects a bounded horizon.
6. The analytics module creates category totals and category-by-weekday/hour/month cross-tabs using normalized UTC timestamps; empty calendar buckets remain explicit in the marginal summaries.
7. The UI layer renders the validated aggregates, forecast and descriptive pattern summary using Rich panels and tables. Interactive terminals receive live status indicators; redirected output does not display animation.
8. The CLI can write provenance and temporal-pattern JSON reports. The model module is an optional Python API for caller-supplied targets; it is not automatically trained by the CLI.

## Package boundaries

- data.py: schema, CSV I/O, and validation.
- features.py: temporal and spatial features and cell aggregation.
- forecast.py: baseline daily trend and relative forecast labels.
- model.py: optional Random Forest regression wrapper and trusted local persistence.
- provenance.py: reproducibility manifest generation and source-stability checks.
- analytics.py: descriptive temporal/category aggregates and cross-tab reports.
- jsonio.py: shared atomic JSON serialization with finite-number validation.
- ui.py: Rich dashboard rendering, plain-text fallback, colour controls, and terminal-aware progress status.
- html_report.py: standalone HTML report generation, safe text escaping, inline SVG forecast chart, and atomic output writing.
- cli.py and __main__.py: command-line interface.

## Execution and deployment

CRAVE is a local batch CLI, not a network service. Install it as a Python package or build the supplied Docker image. The Rich dependency provides terminal presentation only; it does not connect to a remote service. No database, API key, external service, or environment variables are required. GitHub Actions runs lint, tests, dependency auditing, provenance-manifest and temporal-pattern CLI smoke checks, distribution build, and a local container build; it does not publish packages or deploy infrastructure.
