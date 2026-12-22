# Data quality & cleaning decisions
- Raw snapshot is intact. Schema is enforced; numeric source fields must parse. Source clock components combine into a timestamp. No station location or time zone is invented.
- Exact duplicates and duplicate hour keys are checked separately: both 0. The full expected hourly calendar 2010-01-01 to 2014-12-31 23:00 is present (including leap day 2012); no inserted or removed rows.
- All 2,067 missing PM2.5 readings remain null. Measurement coverage = 41,757 / 43,824 = 95.2834%; missing flag used separately. Other raw columns have no missing values.
- Normalize wind code cv → CV; trim whitespace; all four observed categories retained and mapped to DimWind. No semantic guess about CV.
- Nonnegative PM2.5, positive pressure and nonnegative cumulative weather fields validated. Two zero PM2.5 readings retained as source observations, not confused with missing.
- IQR upper fence 299, 1,773 readings above fence, maximum 994; high observations may represent meaningful episodes. Flag them, don't remove/cap/impute. One dew-point-above-temperature row flagged for follow-up without changing source meteorology. No unsupported assumptions about calibration.
- Fixed high-reading analysis flag threshold 221 µg/m³ (observed dataset P90, inclusive); 4,205 hours, 10.0702% of valid observations. This is descriptive and not a public-health or regulatory threshold.
- Cleaned fact 43,824 rows, 16 columns; both dimensions matched every fact row. Nullable derived flags inherit missing PM2.5. Audit contains exact source hash and before/after counts.
