# Responsible use and analytical limits

CRAVE is an educational and research engineering prototype. Its bundled incident data is synthetic. Do not assume the sample represents real crime patterns, actual reporting rates, or any jurisdiction.

The geographic risk_score is a hand-designed aggregation of incident count, crime-type diversity, and weekend counts. It is not a calibrated probability, causal estimate, individual risk score, or validated measure of future harm. The forecast is a simple recent linear-trend baseline. It does not model reporting bias, seasonality, policy changes, population exposure, spatial dependence, uncertainty, or changes in data collection.

Do not use CRAVE outputs as the sole basis for law-enforcement deployment, investigation, surveillance, stops, searches, sanctions, resource allocation affecting individuals, or other consequential decisions. Do not upload personal, sensitive, or unlawfully obtained data. Before any research involving real records, establish lawful authority, data minimisation, access controls, retention limits, de-identification, security review, and appropriate ethics oversight.

Any future real-world evaluation would require representative data, documented provenance, temporal and geographic external validation, subgroup and error analysis, calibration and uncertainty analysis, independent review, and ongoing monitoring. Synthetic demonstration results do not satisfy those requirements.


## Provenance manifest handling

A dataset manifest excludes incident identifiers, row-level records, and absolute source paths. It still contains a stable content fingerprint, schema details, record count, timestamp coverage, and software-version metadata. These fields can reveal that two parties hold the same dataset or disclose aspects of a dataset's coverage. Store manifests with the same access controls, retention limits, and sharing restrictions as the source data. A SHA-256 fingerprint verifies byte identity; it does not establish lawful provenance, representativeness, integrity before the hash was created, or analytical validity.


## Temporal-pattern report handling

Weekday, hour, month, and category tables are descriptive summaries of the supplied records. They do not adjust for population exposure, reporting rates, seasonality, changes in data collection, or other confounders, and they do not establish causation or forecast individual events. Small category/time buckets can disclose sensitive information even when direct identifiers and coordinates are removed. Apply minimum-count suppression, controlled access, retention limits, and a documented lawful basis before sharing any report derived from non-synthetic records.


## Terminal display and log handling

The terminal dashboard displays aggregate geographic-cell counts, heuristic scores, relative forecast bands, and category/time summaries. Its visual styling does not increase the analytical validity of these indicators. Treat terminal transcripts, redirected output, shell history, CI logs, and saved reports as potentially sensitive when using any non-synthetic dataset. The `--plain` mode is available for screen readers and predictable line-oriented output; `--no-color` retains structured tables without ANSI colour sequences.


## Offline HTML report handling

The optional HTML dashboard includes aggregate geographic-cell identifiers/counts, forecast values, relative bands, and category summaries. It intentionally excludes incident identifiers and row-level records, but aggregate outputs can still be sensitive. Store and share HTML reports with the same access controls and retention limits as the underlying dataset. The report is self-contained and makes no external network requests. Its browser interactions only filter and sort already-rendered aggregate rows; they do not transmit data. The embedded styles and script are presentation code, not a predictive or operational decision system.
