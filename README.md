# Beijing Air Quality — Monitoring Intelligence

**[Live Interactive Dashboard](https://mdehteshamaslam.github.io/beijing-air-quality-powerbi/)** · [Offline HTML](index.html) · [Project preview](preview.png)

An end-to-end data analytics portfolio project for environmental monitoring teams. The business problem: identify historical concentration patterns, track availability of hourly pollution measurements, and prioritize quality-control investigation without masking missing or unusually high observations.

![Dashboard preview](preview.png)

## Source and reuse

Chen, S. (2015). *Beijing PM2.5* [Dataset]. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5JS49.
- Dataset page: https://archive.ics.uci.edu/dataset/381/beijing+pm2+5+data (verified 22 December 2026).
- Exact downloaded ZIP: https://archive.ics.uci.edu/static/public/381/beijing+pm2+5+data.zip (HTTP 200, 22 December 2026).
- File: PRSA_data_2010.1.1-2014.12.31.csv; original raw CSV preserved without modification. SHA-256: `4127f868775e31b3956522adc0ec75af8937dde6a3896e8beed3a376c6d27f1c`.
- License: [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). UCI grants sharing/adaptation with credit. Changes in this project include normalized column names, timestamp/keys, wind-code capitalization, flags and aggregation; original data remains attributed to Chen. No endorsement implied.
- Source scope: hourly measurements from a US Embassy monitor in Beijing with meteorological observations from Beijing Capital International Airport, 1 January 2010–31 December 2014. This historical single-monitor dataset does not represent every district or current conditions. UCI describes missing values as NA. Clock hours are as recorded; no time-zone conversion.

## Pipeline

1. Download the documented archive; retain the untouched raw CSV.
2. Profile schema, duplicates, type parsing, missingness, numerical ranges and wind codes. Validate expected continuous hourly timestamps.
3. Parse datetime, standardize field names and wind categories, preserve missing concentrations, retain extreme and zero observations, add quality flags.
4. Build a date dimension and wind dimension; export the hourly fact and verify foreign-key coverage.
5. Embed the actual hourly PM2.5 observations and relevant filter keys into a self-contained HTML dashboard. Each slicer recalculates the metrics and charts; offline use requires no internet connection.
6. Recreate reports using the included Power BI model, measures and theme. Run the independently checked dashboard test.

## Before / after quality checks

| Check | Raw | Clean |
|---|---:|---:|
| Hourly slots | 43,824 | 43,824 |
| Duplicate hour keys | 0 | 0 |
| Missing PM2.5 | 2,067 | 2,067 (retained null) |
| Missing hourly keys | 0 | 0 |
| Negative PM2.5 readings | 0 | 0 |
| Zero readings | 2 | 2 (retained) |
| PM2.5 > 299 (IQR fence) | 1,773 | 1,773 (flagged) |
| Dew point above temperature | 1 | 1 (flagged) |
| Unique wind codes | 4 | 4 (cv normalized to CV) |

The complete profile, source hash and cleaned-table checks are in docs/quality_report.json, with detailed cleaning decisions and data dictionary in docs/. No data rows discarded, no PM2.5 imputation, no arbitrary clipping. Missing coverage may bias comparisons.

## KPI definitions and dashboard design

- Mean/median PM2.5: observed hourly values only, in µg/m³; each hour equally weighted.
- Coverage: count of non-null PM2.5 / hourly slots under the filters. Not the operational uptime of an entire sensor network.
- High-reading share: observed PM2.5 ≥221 µg/m³ divided by observed hours. 221 is the full-dataset 90th percentile, fixed across selections; inclusive ties mean share slightly exceeds 10%. It is **not** a health or compliance standard.
- Monthly mean curve (period trend), clock-hour concentration curve (intra-day association), wind-code mean bars (weather context), coverage bars by year (data quality). Year/season/wind filters update each visual. Reset returns full scope. Monthly gaps reflect excluded or missing periods. Chart hover provides underlying values and sample counts. Data-derived narrative is filtered.
- Model: FactHourly (one observation slot per source hour) related to DimDate and DimWind as many-to-one. All measures dynamically respond to filter context.

## Verified findings

| Metric | Full 2010–2014 period |
|---|---:|
| Hourly slots | 43,824 |
| Observed hours | 41,757 |
| Monitoring coverage | 95.3% |
| Mean PM2.5 | 98.6 µg/m³ |
| Median PM2.5 | 72.0 µg/m³ |
| High reading hours (≥221) | 4,205 (10.1%) |
| Peak observed value | 994 µg/m³ |

- Coverage was lowest in 2011 (8,032/8,760 = 91.7%) and highest in 2013 (8,678/8,760 = 99.1%). Prioritize missing-pattern investigation for the earlier years.
- CV had the highest observed category mean (126.2 µg/m³; 8,944 readings) versus NW (70.1; 13,484). Differences are associations, not wind-driven causal estimates. Compare within season/year and corroborate with other monitors.
- Highest monthly mean was January 2013 (193.3 µg/m³; 739 readings). Across all years, 01:00 was the highest clock-hour mean (113.7) vs 15:00 lowest (85.5). Review historical episodes and potential confounders before designing operational response.
- Mean exceeds median; the observed distribution is right-skewed. Retaining legitimate extremes and explicitly reporting coverage is more faithful than suppressing them.

## Run / import

Open root index.html directly in any modern browser, or use the live dashboard above. No dependencies for HTML. For the full directory structure, extract beijing-air-quality-powerbi.zip; root repository includes browseable key artifacts, while original hierarchy and all supporting materials are in the project ZIP.

```bash
python -m pip install -r requirements.txt
python src/clean.py
python src/preview.py
node src/test-dashboard.js
```

Raw snapshot already supplied. Python script fails on unexpected keys/types/ranges instead of silently altering records. Preview is a static Matplotlib rendering of the same full-scope values/layout, not a browser screenshot. Power BI Desktop: import data/clean/FactHourly.csv, DimDate.csv and DimWind.csv, follow powerbi/Model.md, add DAX from Measures.dax and import theme.json. Native PBIX is not included because Power BI Desktop itself is not available in this environment.

## Caveats

Historical, observational, single pollution monitoring location; meteorology comes from a different location. Missingness may be non-random; no inference about unmeasured hours. Category code CV is not assigned a new physical meaning. Hourly threshold uses the dataset distribution and is not a health guideline. A citywide claim, emissions attribution, causal weather effect or forecast would require additional data and validation.

## Repository contents

- index.html — fully offline, functional interactive dashboard
- preview.png — static dashboard preview
- data/raw/ — unmodified UCI CSV (CC BY 4.0)
- data/clean/ — hourly fact, date dimension, wind dimension
- src/ — cleaning and dashboard-generation source, preview and functional test
- docs/ — data dictionary, quality notes and JSON audit
- powerbi/ — model, DAX and theme
- requirements.txt — pinned Python dependencies
