# Ingestion

- Detect the input format from the file extension and use the corresponding reader in `dataviz_forge.ingestion`.
- Supported local formats: `.xlsx`, `.xlsm`, `.xls`, `.ods`, `.csv`, `.tsv`, `.parquet`, and `.json`. XLS, ODS, and Parquet may require `dataviz-forge[formats]`.
- Google Sheets is supported through `gspread` when installed with `dataviz-forge[gsheets]` and configured with the user's service-account credentials. Never request or expose credentials in a report.
- For workbooks with multiple tabs, list the tab names. Use the user's selection; otherwise use the first tab only after clearly disclosing that default. Ask a clarifying question if sheet choice changes the analysis.
- Read only. Always write outputs to a different path from the source.
- For unsupported/ambiguous data encodings or unavailable optional readers, explain the missing dependency and offer a local conversion route rather than guessing.
