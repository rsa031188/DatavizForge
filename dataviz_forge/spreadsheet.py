"""Reformat an XLSX copy with readable styles while retaining formulas and source data."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

PRESETS: dict[str, dict[str, str]] = {
    "modern": {"header": "3157D5", "header_text": "FFFFFF", "stripe": "F2F6FC", "accent": "13A58E"},
    "mono": {"header": "252525", "header_text": "FFFFFF", "stripe": "F3F3F3", "accent": "777777"},
    "gov": {"header": "17365D", "header_text": "FFFFFF", "stripe": "EAF0F6", "accent": "2F75B5"},
}


def reformat_spreadsheet(
    source: str | Path,
    output: str | Path,
    sheet: str | int | None = None,
    preset: str = "modern",
) -> Path:
    """Format an XLSX/XLSM copy and refuse to overwrite the original workbook."""
    source_path, target = Path(source).expanduser().resolve(), Path(output).expanduser().resolve()
    if source_path == target:
        raise ValueError("Output path must differ from the input; the original is never overwritten.")
    if source_path.suffix.lower() not in {".xlsx", ".xlsm"}:
        raise ValueError("Spreadsheet reformatting currently supports .xlsx and .xlsm inputs.")
    if preset not in PRESETS:
        raise ValueError(f"Unknown preset '{preset}'. Choose from: {', '.join(PRESETS)}.")
    if not source_path.is_file():
        raise FileNotFoundError(f"Input file does not exist: {source_path}")

    keep_vba = source_path.suffix.lower() == ".xlsm"
    workbook = load_workbook(source_path, keep_vba=keep_vba)
    worksheet = _select_worksheet(workbook, sheet)
    colors = PRESETS[preset]
    header_fill = PatternFill("solid", fgColor=colors["header"])
    stripe_fill = PatternFill("solid", fgColor=colors["stripe"])
    header_font = Font(name="Aptos", bold=True, color=colors["header_text"], size=10)
    bottom_border = Border(bottom=Side(style="thin", color=colors["accent"]))

    worksheet.freeze_panes = "A2"
    if worksheet.max_row >= 1 and worksheet.max_column >= 1:
        worksheet.auto_filter.ref = worksheet.dimensions
    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        cell.border = bottom_border
    worksheet.row_dimensions[1].height = 30

    for row in worksheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top")
            if cell.row % 2 == 0:
                cell.fill = stripe_fill

    numeric_columns: list[int] = []
    for col_idx in range(1, worksheet.max_column + 1):
        letter = get_column_letter(col_idx)
        max_len = 0
        numeric_count = 0
        for cell in worksheet[letter]:
            if cell.value is not None:
                max_len = max(max_len, len(str(cell.value)))
                if cell.row > 1 and isinstance(cell.value, (int, float)) and not isinstance(cell.value, bool):
                    numeric_count += 1
        worksheet.column_dimensions[letter].width = min(max(max_len + 2, 12), 38)
        if numeric_count:
            numeric_columns.append(col_idx)
            worksheet.conditional_formatting.add(
                f"{letter}2:{letter}{worksheet.max_row}",
                ColorScaleRule(start_type="min", start_color="FFFFFF", mid_type="percentile", mid_value=50,
                               mid_color=colors["stripe"], end_type="max", end_color=colors["accent"]),
            )

    if numeric_columns and worksheet.max_row > 2 and worksheet.max_column > 1:
        chart = BarChart()
        chart.type = "col"
        chart.style = 10
        chart.title = "Numeric overview"
        chart.y_axis.title = "Value"
        chart.x_axis.title = str(worksheet.cell(1, 1).value or "Category")
        chart.height, chart.width = 8, 16
        values = Reference(worksheet, min_col=numeric_columns[0], min_row=1, max_row=min(worksheet.max_row, 31))
        categories = Reference(worksheet, min_col=1, min_row=2, max_row=min(worksheet.max_row, 31))
        chart.add_data(values, titles_from_data=True)
        chart.set_categories(categories)
        worksheet.add_chart(chart, f"{get_column_letter(worksheet.max_column + 2)}2")

    target.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(target)
    return target


def _select_worksheet(workbook: Any, sheet: str | int | None) -> Any:
    if sheet is None:
        return workbook.active
    if isinstance(sheet, int):
        if not 0 <= sheet < len(workbook.worksheets):
            raise ValueError(f"Worksheet index {sheet} is out of range.")
        return workbook.worksheets[sheet]
    if sheet not in workbook.sheetnames:
        raise ValueError(f"Worksheet '{sheet}' was not found. Available: {', '.join(workbook.sheetnames)}.")
    return workbook[sheet]
