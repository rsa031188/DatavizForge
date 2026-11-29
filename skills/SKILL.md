---
name: dataviz-forge
description: Use when a user wants spreadsheet data designed, analyzed, treated transparently, visualized as an interactive HTML dashboard, or reformatted as a workbook.
version: 0.2.0
---

# DataViz Forge

## When to use

Use this skill as the entry point for spreadsheet design and data analysis. It supports profiling, conservative treatment, KPI selection, dashboard information architecture, data storytelling, and workbook reformatting. It works with local XLSX/XLSM, XLS, ODS, CSV, TSV, Parquet, and JSON sources, plus Google Sheets when the optional integration and credentials are available.

## Pipeline

1. **Frame:** restate the decision or question the output should support. Identify the audience, source sheet, intended filters, and level of visual detail.
2. **Ingest:** identify the source format, list worksheet tabs when available, and select the requested sheet. If several sheets exist and the intended source is unclear, ask which one is authoritative rather than silently combining unrelated tabs.
3. **Analyze and treat:** profile dimensions, data types, missing cells, duplicates, numeric summaries, and IQR outliers. Normalize only high-confidence dates/currency values and report every transformation.
4. **Design:** choose the smallest set of KPIs and complementary views that answer the framed question. Use hierarchy, consistent color, readable labels, and restrained visual emphasis.
5. **Visualize and deliver:** choose dashboard, reformatted workbook, or both based on the user's request. Use the `modern` preset/theme by default. Keep dashboards self-contained and offline-capable, and provide the quality report.

## Rules

- Never overwrite the user's source file or silently discard rows or columns.
- Never invent values, measures, or business interpretations. Ask about ambiguous columns or source sheets when the ambiguity changes the result.
- Always deliver a quality report listing missing values, exact duplicates, outliers, and applied changes.
- Use offline-capable assets for dashboards. Do not send sensitive data to external APIs without explicit consent.
- Prefer the simplest visualization that answers the request. State assumptions and confidence; do not turn descriptive observations into causal claims.
- Match chart type to the question: trend over time, rank or comparison for categories, distribution for ranges, share for composition, and scatter for relationships.
- Use at most one strong accent color for emphasis and avoid encoding meaning only through color.
- Label values directly when practical, keep units explicit, and disclose aggregation, missing-data handling, and denominator changes.
- Use animation for a presentation/demo request; avoid gratuitous animation.
- Use the `modern` spreadsheet preset for requests such as “make this spreadsheet look better” unless another preset is requested.
- For “both”, create both artifacts and their quality report.

## Sub-skills

- [Ingestion](ingest.md)
- [Analysis](analysis.md)
- [Profiling and treatment](profile.md)
- [Visual and dashboard design](design.md)
- [Dashboard generation](dashboard.md)
- [Spreadsheet reformatting](respreadsheet.md)

## Example interaction

**User:** “Create an interactive dashboard from `sales.xlsx` and tell me if any columns need attention.”

**Agent:** Inspect the workbook tabs, select the requested or clearly appropriate sheet (ask if ambiguous), profile and conservatively normalize the values, then provide the standalone HTML dashboard and JSON quality report. Explain which fields drove the charts and disclose any limitations or assumptions.
