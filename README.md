# CRAVE

## Crime Risk Analytics and Forecasting Engine

CRAVE is a Python command-line tool and library for exploratory analysis of **synthetic crime incident records**. It validates CSV data, derives time and geographic features, groups incidents into rounded geographic cells, calculates transparent aggregate scores, and produces a simple daily trend baseline. Optional walk-forward backtesting measures that baseline against unseen historical windows and compares it with two naïve alternatives. Aggregate dataset profiling can be exported as JSON. An optional Random Forest wrapper is available to experiments that supply their own appropriate target.

CRAVE is a research and engineering prototype. Its scores and forecasts are not calibrated probabilities or validated operational predictions. Do not use them as the basis for enforcement, surveillance, or consequential decisions about individuals. Read the Responsible use guide in docs/responsible-use.md before using data beyond the bundled synthetic example.

## Features

- CSV loading and strict incident schema validation.
- Identifier uniqueness, timestamp parsing, finite coordinate, and latitude/longitude range checks.
- UTC time features and configurable geographic cell precision.
- Aggregate incident counts, crime-type diversity, weekend counts, and a documented heuristic score.
- Daily trend forecast that treats missing historical dates as zero-incident days.
- Chronological rolling-origin backtesting that trains only on data available at each forecast origin.
- Comparison of the trend forecast with last-day and recent 14-day-mean naïve baselines.
- MAE, RMSE, signed mean error, and WAPE reporting; WAPE is omitted when the evaluation actual total is zero.
- Aggregate dataset profile with temporal coverage, daily volume, crime-type composition, and rounded geographic-cell summaries.
- Atomic JSON profile export without incident identifiers or row-level records.
- Relative LOW, MEDIUM, and HIGH labels for forecast values.
- Optional Random Forest regression API with input validation, MAE/RMSE evaluation, and local model persistence.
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

For runtime dependencies only, run python -m pip install . from the repository root. The supported dependency ranges are declared in pyproject.toml; requirements-runtime.txt lists only production dependencies and requirements.txt adds the development tools.

## Usage

Run the bundled synthetic dataset from the repository root:

    crave data/sample_crime_data.csv

Equivalent module and compatibility entry points:

    python -m crave data/sample_crime_data.csv
    python main.py data/sample_crime_data.csv

Run chronological backtesting and export an aggregate dataset profile:

    crave data/sample_crime_data.csv --backtest-horizon 7 --backtest-min-train-days 28 --profile-json reports/dataset-profile.json

Available options:

- --forecast-days accepts 1-365.
- --top-cells must be at least 1.
- --grid-precision accepts 0-6 decimal places.
- --backtest-horizon enables backtesting and accepts 1-365 days.
- --backtest-min-train-days sets the minimum calendar history per backtest origin (default 28; minimum 2).
- --backtest-step-days controls the number of days between forecast origins. It defaults to the horizon, so evaluation windows do not overlap.
- --profile-json writes aggregate dataset diagnostics to the given path. It cannot overwrite the input CSV.

Input CSV files must contain incident_id, timestamp, latitude, longitude, and crime_type. Incident identifiers must be non-empty and unique; timestamps must be parseable; coordinates must be finite and within valid geographic bounds; crime labels must be non-empty strings. Timestamps are normalised to UTC.

Backtesting evaluates the configured historical forecast windows in chronological order. Every training window ends on its forecast origin, and metrics use only subsequent dates. It compares the CRAVE trend baseline with the count on the last training day and the mean count over the last 14 calendar days. These retrospective metrics are useful diagnostics, not a guarantee of future accuracy or operational validation. A short dataset may not contain enough complete training and forecast windows.

The JSON profile contains aggregate counts, date coverage, category shares, rounded-cell counts, coordinate bounds, and daily-volume summaries. It excludes incident identifiers and row-level records, but aggregate location, time, and category information can still be sensitive. Protect profile files as you would protect the source dataset.

## Python API

    from crave.backtesting import (
        compare_backtest_forecasters,
        rolling_origin_backtest,
        summarize_backtest,
    )
    from crave.data import load_csv
    from crave.features import aggregate_risk_cells, build_features
    from crave.forecast import (
        add_risk_level,
        create_daily_forecast,
        create_daily_forecast_from_counts,
    )
    from crave.profile import build_dataset_profile, save_dataset_profile

    incidents = load_csv("data/sample_crime_data.csv")
    features = build_features(incidents, precision=2)
    risk_cells = aggregate_risk_cells(incidents, precision=2)
    forecast = add_risk_level(create_daily_forecast(incidents, days=7))

    backtest = rolling_origin_backtest(incidents, horizon=7, min_train_days=28)
    comparison = compare_backtest_forecasters(backtest)
    metrics = summarize_backtest(backtest)

    profile = build_dataset_profile(incidents, precision=2)
    save_dataset_profile(profile, "reports/dataset-profile.json")

The CrimeRiskModel class is an optional regression helper. It does not select a target variable for the caller. Supply a clearly defined, leakage-free target and evaluate it with an appropriate temporal and/or geographic holdout. Only load joblib model files from trusted sources because deserialising untrusted joblib files can execute code.

## Configuration

CRAVE currently needs no environment variables, API keys, database, or external service. .env.example documents this intentionally empty configuration. CLI options are listed above.

## Architecture

The CLI calls the data validation layer, feature engineering and risk-cell aggregation, then the daily forecast baseline. The optional backtesting module evaluates forecasts at rolling chronological origins, while the profile module generates aggregate dataset diagnostics. The Random Forest helper is separate and is not automatically trained or used by the CLI. See docs/architecture.md for module boundaries and execution flow.

## Tests and quality checks

Install development tools with python -m pip install -e ".[dev]", then run:

    ruff check .
    python -m pytest -q
    python -m build

GitHub Actions runs linting, dependency auditing against requirements-runtime.txt, tests, CLI smoke tests for the standard and backtesting/profile workflows, and package builds on Python 3.10, 3.11, 3.12, and 3.13, then builds and runs the Docker image. No artifacts are published and no cloud resources are created.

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
- **Insufficient backtest history:** lower --backtest-min-train-days only when the smaller training window is methodologically defensible, or use a dataset covering more calendar days.
- **No module named crave:** install the project from its repository root with python -m pip install -e ".[dev]".
- **Model load errors:** check that the file was created by a compatible CRAVE/Python/scikit-learn version and comes from a trusted source.

## Project structure

    .
    ├── .github/workflows/ci.yml
    ├── data/sample_crime_data.csv
    ├── docs/
    │   ├── architecture.md
    │   └── responsible-use.md
    ├── src/crave/
    │   ├── __init__.py
    │   ├── __main__.py
    │   ├── backtesting.py
    │   ├── cli.py
    │   ├── data.py
    │   ├── features.py
    │   ├── forecast.py
    │   ├── model.py
    │   └── profile.py
    ├── tests/
    │   ├── test_backtesting.py
    │   ├── test_cli_extended.py
    │   ├── test_crave.py
    │   └── test_profile.py
    ├── .env.example
    ├── CHANGELOG.md
    ├── Dockerfile
    ├── PLAN.md
    ├── PROGRESS.md
    ├── pyproject.toml
    ├── requirements-runtime.txt
    ├── requirements.txt
    └── README.md
