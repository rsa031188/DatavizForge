"""Spreadsheet ingestion helpers for local files and Google Sheets."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

SUPPORTED_EXTENSIONS = {".xlsx", ".xlsm", ".xls", ".ods", ".csv", ".tsv", ".parquet", ".json"}


def list_sheets(path: str | Path) -> list[str]:
    """Return worksheet names for Excel/ODS files, or an empty list otherwise."""
    source = Path(path)
    suffix = source.suffix.lower()
    if suffix in {".xlsx", ".xlsm"}:
        return list(pd.ExcelFile(source, engine="openpyxl").sheet_names)
    if suffix == ".xls":
        try:
            return list(pd.ExcelFile(source, engine="xlrd").sheet_names)
        except ImportError as exc:
            raise ImportError("Reading .xls requires the optional 'xlrd' package (pip install 'dataviz-forge[formats]').") from exc
    if suffix == ".ods":
        try:
            return list(pd.ExcelFile(source, engine="odf").sheet_names)
        except ImportError as exc:
            raise ImportError("Reading .ods requires the optional 'odfpy' package (pip install 'dataviz-forge[formats]').") from exc
    return []


def load_spreadsheet(source: str | Path, sheet: str | int | None = None) -> pd.DataFrame:
    """Load a supported local spreadsheet or a public Google Sheets URL."""
    value = str(source)
    if value.startswith(("https://", "http://")):
        if "docs.google.com/spreadsheets" not in value:
            raise ValueError("Only Google Sheets URLs are supported for remote sources.")
        return _load_google_sheet(value, sheet)

    path = Path(source).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"Input file does not exist: {path}")
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension '{suffix}'. Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}.")

    if suffix in {".xlsx", ".xlsm"}:
        return pd.read_excel(path, sheet_name=sheet if sheet is not None else 0, engine="openpyxl")
    if suffix == ".xls":
        try:
            return pd.read_excel(path, sheet_name=sheet if sheet is not None else 0, engine="xlrd")
        except ImportError as exc:
            raise ImportError("Reading .xls requires xlrd. Install it with: pip install 'dataviz-forge[formats]'") from exc
    if suffix == ".ods":
        try:
            return pd.read_excel(path, sheet_name=sheet if sheet is not None else 0, engine="odf")
        except ImportError as exc:
            raise ImportError("Reading .ods requires odfpy. Install it with: pip install 'dataviz-forge[formats]'") from exc
    if suffix in {".csv", ".tsv"}:
        delimiter = "\t" if suffix == ".tsv" else None
        return pd.read_csv(path, sep=delimiter, engine="python" if delimiter is None else "c", encoding="utf-8-sig")
    if suffix == ".parquet":
        try:
            return pd.read_parquet(path)
        except ImportError as exc:
            raise ImportError("Reading Parquet requires pyarrow or fastparquet. Install with: pip install 'dataviz-forge[formats]'") from exc
    if suffix == ".json":
        try:
            return pd.read_json(path, orient="records")
        except ValueError:
            return pd.read_json(path)
    raise AssertionError("Extension validation should have handled this input.")


def _load_google_sheet(url: str, sheet: str | int | None) -> pd.DataFrame:
    """Read a Google Sheet using optional gspread credentials configured in the environment."""
    try:
        import gspread
    except ImportError as exc:
        raise ImportError("Google Sheets support requires gspread. Install with: pip install 'dataviz-forge[gsheets]'") from exc

    match = re.search(r"/spreadsheets/d/([\w-]+)", url)
    if not match:
        raise ValueError("Could not identify the spreadsheet ID in the Google Sheets URL.")
    client = gspread.service_account()
    book = client.open_by_key(match.group(1))
    if isinstance(sheet, int):
        worksheet = book.get_worksheet(sheet)
        if worksheet is None:
            raise ValueError(f"Worksheet index {sheet} does not exist.")
    elif isinstance(sheet, str):
        worksheet = book.worksheet(sheet)
    else:
        worksheet = book.sheet1
    rows = worksheet.get_all_records()
    return pd.DataFrame(rows)
