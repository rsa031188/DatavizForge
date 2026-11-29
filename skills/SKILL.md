---
name: dataviz-forge
description: Use when a user wants spreadsheet data profiled, cleaned transparently, visualized as an interactive HTML dashboard, or reformatted as a workbook.
version: 0.1.0
---

# DataViz Forge

## When to use

Use this skill when a user asks to analyze or visualize a spreadsheet, make a dashboard from workbook data, improve the appearance or usability of a spreadsheet, or create both outputs. It supports local XLSX/XLSM, XLS, ODS, CSV, TSV, Parquet, JSON, and Google Sheets when the optional integration and credentials are available.

## Pipeline

1. **Ingest:** identify the source format, list worksheet tabs when available, and select the requested sheet. If several sheets exist and the intended source is unclear, ask which one is authoritative rather than silently combining unrelated tabs.
2. **Treat:** profile dimensions, data types, missing cells, duplicates, numeric summaries, and IQR outliers. Normalize only high-confidence dates/currency values and report every transformation.
3. **Visualize:** choose dashboard, reformatted workbook, or both based on the user's request. Use the `modern` preset/theme by default. Keep dashboards self-contained and offline-capable.
4. **Deliver:** provide the generated file(s), a quality report, one or two sentences explaining design choices, and useful next steps.

## Rules

- Never overwrite the user's source file or silently discard rows or columns.
- Never invent values, measures, or business interpretations. Ask about ambiguous columns or source sheets when the ambiguity changes the result.
- Always deliver a quality report listing missing values, exact duplicates, outliers, and applied changes.
- Use offline-capable assets for dashboards. Do not send sensitive data to external APIs without explicit consent.
- Prefer the simplest visualization that answers the request. Use animation for a presentation/demo request; avoid gratuitous animation.
- Use the `modern` spreadsheet preset for requests such as “make this spreadsheet look better” unless another preset is requested.
- For “both”, create both artifacts and their quality report.

## Sub-skills

- [Ingestion](ingest.md)
- [Profiling and treatment](profile.md)
- [Dashboard generation](dashboard.md)
- [Spreadsheet reformatting](respreadsheet.md)

## Example interaction

**User:** “Create an interactive dashboard from `sales.xlsx` and tell me if any columns need attention.”

**Agent:** Inspect the workbook tabs, select the requested or clearly appropriate sheet (ask if ambiguous), profile and conservatively normalize the values, then provide the standalone HTML dashboard and JSON quality report. Explain which fields drove the charts and disclose any limitations or assumptions.
