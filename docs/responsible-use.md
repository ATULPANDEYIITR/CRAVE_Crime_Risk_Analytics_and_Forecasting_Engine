# Responsible use and analytical limits

CRAVE is an educational and research engineering prototype. Its bundled incident data is synthetic. Do not assume the sample represents real crime patterns, actual reporting rates, or any jurisdiction.

The geographic risk_score is a hand-designed aggregation of incident count, crime-type diversity, and weekend counts. It is not a calibrated probability, causal estimate, individual risk score, or validated measure of future harm. The forecast is a simple recent linear-trend baseline. It does not model reporting bias, seasonality, policy changes, population exposure, spatial dependence, uncertainty, or changes in data collection.

The rolling-origin backtest is a retrospective diagnostic. It keeps forecast targets after each training origin and compares the trend baseline with two simple alternatives. It does not correct biased or incomplete source records, establish causal validity, demonstrate transfer to another geography, or guarantee future performance. Good retrospective error metrics do not make a model suitable for enforcement or other consequential uses.

The dataset profile omits incident identifiers and row-level records, but aggregate date coverage, category shares, geographic bounds, and rounded-cell counts may still reveal sensitive location or operational patterns. Treat exported profile files as sensitive when their source data is sensitive. Do not publish them without appropriate authority and review.

Do not use CRAVE outputs as the sole basis for law-enforcement deployment, investigation, surveillance, stops, searches, sanctions, resource allocation affecting individuals, or other consequential decisions. Do not upload personal, sensitive, or unlawfully obtained data. Before any research involving real records, establish lawful authority, data minimisation, access controls, retention limits, de-identification, security review, and appropriate ethics oversight.

Any future real-world evaluation would require representative data, documented provenance, temporal and geographic external validation, subgroup and error analysis, calibration and uncertainty analysis, independent review, and ongoing monitoring. Synthetic demonstration results do not satisfy those requirements.
