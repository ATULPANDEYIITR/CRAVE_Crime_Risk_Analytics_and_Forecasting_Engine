# CRAVE terminal interface

## Overview

CRAVE uses a local terminal dashboard for its interactive presentation. The interface is implemented with Rich and remains part of the existing Python CLI; it does not create a web server or send data to an external service.

## Dashboard sections

1. **Header and summary cards** show the CRAVE workspace name, incident-record count, aggregate-cell count, and category count.
2. **Leading geographic aggregates** displays the rounded cell identifier, incident count, category diversity, weekend count, and transparent heuristic score.
3. **Daily baseline forecast** presents dates, expected counts, trend labels, and relative forecast bands.
4. **Descriptive pattern snapshot** summarizes the most represented category, weekday, hour, and month.
5. **Generated artifacts** lists JSON manifest and temporal-pattern report paths when requested.
6. **Responsible interpretation** reminds users that all displayed scores and forecasts are exploratory.

The display uses descriptive terms such as “most represented” rather than implying that a high observed count proves a dangerous location or time.

## Output modes

Default dashboard:

```powershell
crave data/sample_crime_data.csv
```

Dashboard without ANSI colours:

```powershell
crave data/sample_crime_data.csv --no-color
```

Stable line-oriented output for shell pipelines, screen readers, and saved logs:

```powershell
crave data/sample_crime_data.csv --plain
```

Progress indicators appear only when the program is connected to an interactive terminal. They do not write animated control sequences into redirected output.

## Accessibility and safety

- `--plain` avoids panels, tables, colour, and animation.
- `--no-color` keeps table structure while disabling ANSI colour sequences.
- Dataset-derived labels are rendered as literal text, not interpreted as Rich markup.
- The terminal UI does not alter analytics, ranking logic, forecast values, or risk labels.
- Forecast bands remain relative labels; they are not probabilities or validated predictions.
- Terminal transcripts and CI logs can contain dataset summaries. Protect them like other derived data when using non-synthetic records.

## Design tokens

| UI element | Visual treatment |
|---|---|
| Workspace header | Bright cyan |
| Primary summary | Cyan, magenta, green cards |
| Aggregate table | Cyan headings and magenta heuristic score |
| Forecast bands | Green LOW, yellow MEDIUM, red HIGH |
| Pattern snapshot | Magenta panel |
| Responsible-use note | Yellow warning panel |
| Completed execution | Green confirmation text |

These colours are presentation cues only. They do not assign a new meaning or validity to the underlying measures.


## Offline browser dashboard

Generate a standalone HTML dashboard:

```powershell
crave data/sample_crime_data.csv --html-report reports/crave-dashboard.html
```

Open the resulting file locally in a browser. The report contains responsive summary cards, a geographic aggregate table with client-side search and sorting, an inline SVG forecast chart, relative forecast labels, and category-composition bars. It contains its own CSS and JavaScript and makes no external network requests. No web server or frontend build process is required.

The HTML report excludes incident identifiers and row-level records. It still includes aggregate cell identifiers and counts, so it should be protected as a derived data artifact when it is created from non-synthetic data.
