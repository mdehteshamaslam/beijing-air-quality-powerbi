# Data dictionary

Source: Chen, S. (2015). Beijing PM2.5 [Dataset]. UCI ML Repository. https://doi.org/10.24432/C5JS49. See README for license and download.

| Source column | Clean counterpart | Type / unit | Meaning and transformation |
|---|---|---|---|
| No | SourceRowID | Integer | Original row identifier; preserved. |
| year, month, day | Timestamp, DateKey | datetime, integer | Calendar components combined with hour; source clock preserved, no inferred time-zone conversion. |
| hour | Hour, Timestamp | integer 0–23 | Hour of source day. |
| pm2.5 | PM25 | decimal µg/m³, nullable | Observed fine-particulate concentration; NA becomes blank. Zero retained, no imputation. |
| DEWP | DewPointC | decimal °C | Meteorological dew point. |
| TEMP | TemperatureC | decimal °C | Meteorological air temperature. |
| PRES | PressurehPa | decimal hPa | Atmospheric pressure. |
| cbwd | WindCode | text | Combined wind direction category; NE/NW/SE and raw cv normalized to CV, without interpreting undocumented code. |
| Iws | CumulativeWindSpeed | decimal m/s | Source cumulative wind speed field, not instantaneous speed; preserve original. |
| Is | CumulativeSnowHours | integer hours | Source cumulative snow hours. |
| Ir | CumulativeRainHours | integer hours | Source cumulative rain hours. |
| derived | HasReading | 0/1 | 1 if PM25 present, 0 if missing. |
| derived | HighObserved | nullable 0/1 | PM25 ≥221, fixed full-source 90th percentile. Null if PM25 missing. |
| derived | HighIQRFlag | nullable 0/1 | PM25 >299 (upper Tukey fence from full observed distribution); retained values for review. Null if missing. |
| derived | DewAboveTempFlag | 0/1 | Dew point above recorded temperature; flag without alteration. |

DimDate: Date (date), DateKey (YYYYMMDD int), Year, Month (int), MonthName (abbreviated text), YearMonth (YYYY-MM text), Season (Northern Hemisphere calendar season, winter Dec–Feb, spring Mar–May, summer Jun–Aug, autumn Sep–Nov). DimWind: WindCode (text primary key), WindLabel (display label).
