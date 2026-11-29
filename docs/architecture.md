# Architecture

DataViz Forge follows four explicit stages: **ingestion → treatment → visualization → delivery**. The `DataVizForge` class in `agent.py` coordinates these stages; each stage can also be called independently through the Python API.

## Ingestion

`ingestion.py` dispatches by file extension. Pandas handles CSV, TSV, JSON, Excel, ODS, and Parquet readers; Excel/ODS/Parquet support may require the `formats` extra. Google Sheets URLs are read via `gspread` and the configured service-account credentials. The original file is read-only throughout this workflow. `list_sheets()` exposes workbook tabs, and the CLI warns when it defaults to the first one.

## Treatment and quality report

`profiling.py` records dimensions, dtypes, missing values, exact duplicate rows, numeric summaries, and IQR outlier counts. Date parsing and currency conversion are deliberately conservative and only applied when the column name/value pattern provides a strong signal. Every conversion is listed in `changes`; no rows are silently dropped and duplicate/outlier records are never removed automatically. The report has a headline, explicit changes, and raw/normalized profiling snapshots.

## Visualization

`dashboard.py` selects charts from available date, categorical, and numeric fields. It renders a single HTML file containing the data, CSS, Chart.js library, and interactive filtering code. The charts include a trend where date data exists, category comparisons, distributions, and numeric relationships where the input supports them. If fields are ambiguous, charts fall back to row counts rather than inventing measures.

## Workbook formatting

`spreadsheet.py` uses openpyxl to save a separate XLSX/XLSM copy, preserving formulas and macros where possible. It styles the header, applies zebra stripes, freezes the header, enables filtering, sizes columns, applies numeric color scales, and adds a native column chart when suitable numeric columns exist. The function rejects an output path identical to the input path.

## CLI and delivery

Click exposes `dashboard`, `respread`, and `forge`; Rich reports progress. Dashboard and full-pipeline commands write a machine-readable `quality_report.json` next to the generated dashboard. Errors are converted to nonzero CLI exit codes. User-supplied data is not sent to an external service by this package; Google Sheets access is explicit and requires the user's own credentials.
