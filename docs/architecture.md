# CRAVE architecture

## Runtime flow

1. The CLI accepts a CSV path and validates the incident schema.
2. The data layer checks identifiers, timestamps, numeric coordinates, coordinate bounds, and crime labels. Parsed timestamps are normalised to UTC.
3. The feature layer derives calendar features and rounded latitude/longitude cells.
4. The aggregation layer produces one row per cell, counts incidents and crime-type diversity, and calculates a transparent heuristic score.
5. The forecasting layer fills missing historical calendar days with zero counts, fits a simple trend to recent daily counts, and projects a bounded horizon.
6. Optional rolling-origin backtesting builds a complete daily calendar, creates chronological training windows, and evaluates only dates after each forecast origin. It compares the trend baseline with last-day and recent 14-day-mean baselines.
7. Optional dataset profiling reports aggregate temporal coverage, daily volume, crime-type composition, geographic bounds, and rounded-cell counts. JSON output contains no incident identifiers or row-level records.

The CLI always runs the standard aggregate analysis. Backtesting is enabled with --backtest-horizon. Aggregate profiling is exported with --profile-json.

## Package boundaries

- data.py: schema, CSV I/O, and validation.
- features.py: temporal and spatial features and cell aggregation.
- forecast.py: daily-count trend baseline, calendar alignment, and relative forecast labels.
- backtesting.py: chronological rolling-origin evaluation, naïve forecast comparisons, and retrospective error metrics.
- profile.py: aggregate dataset profile construction and atomic JSON persistence.
- model.py: optional Random Forest regression wrapper and trusted local persistence.
- cli.py and __main__.py: command-line interface and workflow orchestration.

## Backtesting design

Each origin receives the complete daily count series through that date, including calendar days with zero incidents. Forecast targets begin on the following day. The default training window minimum is 28 calendar days and the default spacing between origins equals the forecast horizon. The trend forecast is compared with two transparent baselines: the final training day's count and the mean of the last 14 calendar days. Metrics include mean absolute error (MAE), root mean squared error (RMSE), signed mean error, and weighted absolute percentage error (WAPE). WAPE is unavailable when the total actual count is zero.

This is retrospective validation of the implemented baselines. It does not perform hyperparameter selection, infer causal effects, or establish spatial transferability. Researchers evaluating the optional Random Forest helper must define a leakage-free target and use suitable temporal and/or geographic holdouts.

## Dataset profile

The profile is generated only after strict schema validation. It records total rows and unique IDs, first and last UTC timestamps, calendar-day coverage, zero-incident days, crime-category counts and shares, geographic bounds, rounded-cell counts, and daily-volume summaries. JSON writes use a temporary file in the destination directory followed by an atomic replacement. Aggregate location and category summaries can still be sensitive and must be protected.

## Execution and deployment

CRAVE is a local batch CLI, not a network service. Install it as a Python package or build the supplied Docker image. No database, API key, external service, or environment variables are required. GitHub Actions runs lint, tests, dependency auditing, distribution build, standard and extended CLI smoke tests, and a local container build and run; it does not publish packages or deploy infrastructure.
