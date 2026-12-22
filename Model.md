# Power BI Desktop recreation

Use Power BI Desktop (Windows). This is a reproducible blueprint, not an actual PBIX.

1. Extract the full project ZIP, run `python src/clean.py` from its root if desired. Select Home > Get Data > Text/CSV for **data/clean/FactHourly.csv**, **DimDate.csv** and **DimWind.csv**. Choose UTF-8 and comma. Name the queries exactly FactHourly, DimDate, DimWind.
2. In Power Query assign FactHourly Timestamp as Date/Time, DateKey, SourceRowID and Hour as Whole Number, WindCode as Text, PM25 and meteorology as Decimal Number (integer snow/rain counts also valid), flags as Whole Number. Empty PM25 and HighObserved/HighIQRFlag remain null; never replace with zero. DimDate Date as Date (ISO), DateKey/Year/Month whole number, MonthName/YearMonth/Season text; DimWind fields as text. Load tables.
3. Model view: DimDate[DateKey] (1) → FactHourly[DateKey] (*) and DimWind[WindCode] (1) → FactHourly[WindCode] (*). Single-direction from dimensions to fact, active. Mark DimDate as date table using Date. Sort MonthName by Month; YearMonth lexicographic ISO sort; Hour numeric. No relationship between dimensions.
4. In FactHourly create each named measure in Measures.dax individually. Format coverage and high-share as Percentage (1 decimal); mean/median/P90/max as Decimal (1 decimal); counts as whole number. High flag is fixed at 221 (historical P90), so filtered P90 is not the same as the high-reading definition.
5. Import theme.json from View > Themes > Browse for themes. Suggested 16:9 canvas (1440 × 900); title “Beijing Air Quality”, subtitle with years and source. Across top add slicers DimDate[Year], DimDate[Season], DimWind[WindCode] (CV is raw cv). Add four cards Mean PM2.5, Median PM2.5, Coverage %, High Reading Share %. Place Missing Hours / Observed Hours in card tooltip.
6. Line chart: DimDate[YearMonth] x-axis, Mean PM2.5 y-axis; categorical chronological x, display items with no data if desired, do not fill missing. Hour line: FactHourly[Hour] x-axis, Mean PM2.5 y-axis. Wind horizontal bar: DimWind[WindCode], Mean PM2.5, tooltip Observed Hours. Coverage bars: DimDate[Year], Coverage %, tooltip Observed Hours and Hourly Slots. Use a 0–100% coverage axis.
7. Enable slicer interactions for all charts and cards. Use a reset bookmark with unfiltered state if desired. Add source/license and “historical descriptive threshold, not a health or regulatory standard” text. Add findings from README as static text; unlike HTML these do not respond to filters unless you build dynamic text measures.
8. Verify unfiltered totals: 43,824 slots, 41,757 observed, 2,067 missing, 95.3% coverage, mean 98.6, median 72.0, high share 10.1% (4,205 observed high hours). Cross-check 2014/Winter/NW: 958 slots, 943 observed, mean 89.8 and median 22.0.

## Model grain

One row per source hour in FactHourly, with missing measurements retained. DimDate: one row per calendar day. DimWind: one row per normalized source code. Distinct hourly slots within filters, not an uptime metric for the entire station network. Use observed readings for PM statistics; denominators are measures, not averages of precomputed daily means.
