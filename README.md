# CRAVE

## Crime Risk Analytics and Forecasting Engine

CRAVE is a Python command-line tool and library with a colourful, interactive terminal dashboard for exploratory analysis of **synthetic crime incident records**. It validates CSV data, derives time and geographic features, groups incidents into rounded geographic cells, calculates transparent aggregate scores, and produces a simple daily trend baseline. CRAVE can summarize crime-category patterns by UTC weekday, hour, and month, export aggregate JSON reports, and generate a self-contained interactive HTML dashboard that works offline. The CLI can also export a reproducibility manifest containing the CSV SHA-256 fingerprint, schema fingerprint, record count, UTC coverage, and runtime versions. An optional Random Forest wrapper is available to experiments that supply their own appropriate target.

CRAVE is a research and engineering prototype. Its scores and forecasts are not calibrated probabilities or validated operational predictions. Do not use them as the basis for enforcement, surveillance, or consequential decisions about individuals. Read the Responsible use guide in docs/responsible-use.md before using data beyond the bundled synthetic example.

## Features

- CSV loading and strict incident schema validation.
- Identifier uniqueness, timestamp parsing, finite coordinate, and latitude/longitude range checks.
- UTC time features and configurable geographic cell precision.
- Aggregate incident counts, crime-type diversity, weekend counts, and a documented heuristic score.
- Daily trend forecast that treats missing historical dates as zero-incident days.
- Aggregate crime-category summaries by weekday, hour, and month, with category-normalized cross-tab shares.
- Atomic JSON export of descriptive temporal patterns without incident identifiers, coordinates, or row-level records.
- Dataset provenance manifests with SHA-256 content and schema fingerprints, UTC coverage, and runtime dependency versions.
- Atomic JSON manifest export that excludes incident identifiers, row-level records, and source file paths.
- Relative LOW, MEDIUM, and HIGH labels for forecast values.
- Optional Random Forest regression API with input validation, MAE/RMSE evaluation, and local model persistence.
- Rich terminal dashboard with summary cards, structured tables, relative forecast bands, descriptive-pattern highlights, and interactive progress indicators.
- Accessible line-oriented output through --plain and colour-free tables through --no-color.
- Standalone offline HTML dashboard with an SVG forecast chart, category bars, searchable/sortable cell table, responsive layout, and no external assets or network calls.
- CLI, Python module entry point, automated tests, CI, and Docker build.

## Requirements

- Python 3.10 or later.
- pip and a virtual environment.
- Docker is optional and needed only for container execution.

## Installation

### Windows PowerShell

    py -3 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

### macOS or Linux

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

The terminal interface is powered by Rich, installed automatically as a runtime dependency. For runtime dependencies only, run python -m pip install . from the repository root. The supported dependency ranges are declared in pyproject.toml; requirements-runtime.txt lists only production dependencies and requirements.txt adds the development tools.

## Usage

Run the bundled synthetic dataset from the repository root:

    crave data/sample_crime_data.csv
    crave data/sample_crime_data.csv --manifest-json reports/dataset-manifest.json
    crave data/sample_crime_data.csv --patterns-json reports/temporal-patterns.json
    crave data/sample_crime_data.csv --html-report reports/crave-dashboard.html

Equivalent module and compatibility entry points:

    python -m crave data/sample_crime_data.csv
    python main.py data/sample_crime_data.csv

Available options:

    crave data/sample_crime_data.csv --no-color
    crave data/sample_crime_data.csv --plain

    crave data/sample_crime_data.csv --forecast-days 14 --top-cells 20 --grid-precision 2
    crave --help
    crave --version

The optional --html-report command writes a self-contained HTML dashboard that can be opened locally in a browser; it includes client-side cell search/sorting and an embedded SVG forecast chart, with no CDN, external JavaScript, or server. Protect the HTML file as a derived dataset report. The default terminal interface uses Rich panels, summary cards, structured tables, and live status indicators when connected to an interactive terminal. --no-color retains the dashboard layout without ANSI colours. --plain provides stable line-oriented output for logs, screen readers, and scripts. Progress animation is automatically disabled when output is not an interactive terminal.

--forecast-days accepts 1-365. --top-cells must be at least 1. --grid-precision accepts 0-6 decimal places. The optional --patterns-json report contains descriptive crime-type totals and crime-category cross-tabs by UTC weekday, hour, and month; zero-volume weekday/hour/month buckets are retained. The optional manifest records the exact CSV content hash, file size, validated row count, ordered schema and schema hash, timestamp bounds, and package/runtime versions. It intentionally excludes incident IDs, row records, and absolute source paths. A content hash and aggregate time range can still be sensitive metadata; protect manifests with the same access controls as their source datasets. Temporal category summaries contain aggregate counts, but low-frequency categories and narrow time buckets can still expose sensitive patterns. Apply minimum-count suppression and access controls before sharing reports externally.

Input CSV files must contain incident_id, timestamp, latitude, longitude, and crime_type. Incident identifiers must be non-empty and unique; timestamps must be parseable; coordinates must be finite and within valid geographic bounds; crime labels must be non-empty strings. Timestamps are normalised to UTC.

## Python API

    from crave.analytics import build_temporal_pattern_report, save_temporal_pattern_report
    from crave.data import load_csv
    from crave.features import aggregate_risk_cells, build_features
    from crave.forecast import add_risk_level, create_daily_forecast
    from crave.html_report import build_html_report, save_html_report
    from crave.provenance import build_dataset_manifest, save_dataset_manifest

    incidents = load_csv("data/sample_crime_data.csv")
    features = build_features(incidents, precision=2)
    risk_cells = aggregate_risk_cells(incidents, precision=2)
    forecast = add_risk_level(create_daily_forecast(incidents, days=7))
    manifest = build_dataset_manifest("data/sample_crime_data.csv", expected_frame=incidents)
    save_dataset_manifest(manifest, "reports/dataset-manifest.json")
    patterns = build_temporal_pattern_report(incidents)
    save_temporal_pattern_report(patterns, "reports/temporal-patterns.json")
    html = build_html_report(incidents, risk_cells, forecast, patterns)
    save_html_report(html, "reports/crave-dashboard.html")

The CrimeRiskModel class is an optional regression helper. It does not select a target variable for the caller. Supply a clearly defined, leakage-free target and evaluate it with an appropriate temporal and/or geographic holdout. Only load joblib model files from trusted sources because deserialising untrusted joblib files can execute code.

## Configuration

CRAVE currently needs no environment variables, API keys, database, or external service. .env.example documents this intentionally empty configuration. CLI options are listed above.

## Architecture

The CLI calls the data validation layer, feature engineering and risk-cell aggregation, then the daily forecast baseline. The Random Forest helper is separate and is not automatically trained or used by the CLI. See docs/architecture.md for module boundaries and execution flow, and docs/terminal-ui.md for dashboard layout, accessible modes, and output behaviour.

## Tests and quality checks

Install development tools with python -m pip install -e ".[dev]", then run:

    ruff check .
    python -m pytest -q
    python -m build

GitHub Actions runs linting, dependency auditing against requirements-runtime.txt, tests, standard CLI, provenance-manifest, temporal-pattern report, terminal UI, and offline HTML report smoke checks, and package builds on Python 3.10, 3.11, 3.12, and 3.13, then builds the Docker image. No artifacts are published and no cloud resources are created.

## Docker

Build and run the sample analysis locally:

    docker build -t crave:local .
    docker run --rm crave:local

To analyse a different local CSV, mount its directory and pass the path inside the container (Bash example):

    docker run --rm -v "$(pwd):/data:ro" crave:local /data/incidents.csv

## Data and privacy

The included data is synthetic. When testing with other datasets, use only data you are authorised to process, minimise location and personal data, and do not commit private datasets. The repository ignores common local environment and generated model files. See docs/responsible-use.md for restrictions and evaluation requirements.

## Troubleshooting

- **crave is not recognised:** activate the virtual environment or run python -m crave.
- **Missing columns:** include all five required fields in the CSV header.
- **Invalid coordinates:** latitude must be between -90 and 90; longitude must be between -180 and 180.
- **Invalid timestamps:** use parseable ISO 8601 timestamps; values without an offset are treated as UTC.
- **No module named crave:** install the project from its repository root with python -m pip install -e ".[dev]".
- **Model load errors:** check that the file was created by a compatible CRAVE/Python/scikit-learn version and comes from a trusted source.

## Project structure

    .
    ├── .github/workflows/ci.yml
    ├── data/sample_crime_data.csv
    ├── docs/
    │   ├── architecture.md
    │   ├── responsible-use.md
    │   └── terminal-ui.md
    ├── src/crave/
    │   ├── __init__.py
    │   ├── __main__.py
    │   ├── analytics.py
    │   ├── html_report.py
    │   ├── ui.py
    │   ├── cli.py
    │   ├── data.py
    │   ├── features.py
    │   ├── forecast.py
    │   ├── jsonio.py
    │   └── model.py
    ├── tests/test_crave.py
    ├── tests/test_provenance.py
    ├── tests/test_analytics.py
    ├── tests/test_cli_analytics.py
    ├── tests/test_ui.py
    ├── tests/test_cli_ui.py
    ├── tests/test_html_report.py
    ├── tests/test_cli_html.py
    ├── .env.example
    ├── CHANGELOG.md
    ├── Dockerfile
    ├── PLAN.md
    ├── PROGRESS.md
    ├── pyproject.toml
    ├── requirements-runtime.txt
    ├── requirements.txt
    └── README.md
