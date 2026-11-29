# Spreadsheet reformatting

Create a separate XLSX/XLSM output copy; never overwrite the user's original. Preserve existing formulas and, for XLSM where feasible, VBA content. Use the `modern` preset by default; use `mono` or `gov` only when requested or appropriate to the user's style.

Apply a readable styled header, alternating row fills, frozen header row, autofilter, sensible column widths, numeric conditional formatting, and a native chart when the data supports one. Avoid changing values, formulas, sheet names, or business meaning. State any openpyxl limitations if a workbook contains unsupported features.
