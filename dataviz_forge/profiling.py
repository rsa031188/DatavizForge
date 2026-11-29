"""Data profiling, conservative normalization, and quality-report rendering."""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

_DATE_HINT = re.compile(r"date|time|timestamp|data|dia|month|year", re.IGNORECASE)
_CURRENCY_HINT = re.compile(r"amount|price|cost|revenue|sales|total|value|valor|pre[cç]o|custo|receita|faturamento", re.IGNORECASE)
_CURRENCY_MARK = re.compile(r"R\$|\$|€|£|¥")


def profile_dataframe(frame: pd.DataFrame) -> dict[str, Any]:
    """Summarize shape, dtypes, missing values, exact duplicates, and IQR outliers."""
    numeric = frame.select_dtypes(include=[np.number])
    outliers: dict[str, int] = {}
    for column in numeric.columns:
        values = numeric[column].dropna()
        if len(values) < 4:
            outliers[str(column)] = 0
            continue
        q1, q3 = values.quantile([0.25, 0.75])
        spread = q3 - q1
        outliers[str(column)] = int(((values < q1 - 1.5 * spread) | (values > q3 + 1.5 * spread)).sum())
    return {
        "shape": {"rows": int(frame.shape[0]), "columns": int(frame.shape[1])},
        "columns": [
            {
                "name": str(column),
                "dtype": str(frame[column].dtype),
                "nulls": int(frame[column].isna().sum()),
                "null_pct": round(float(frame[column].isna().mean() * 100), 2) if len(frame) else 0.0,
                "distinct": int(frame[column].nunique(dropna=True)),
            }
            for column in frame.columns
        ],
        "null_cells": int(frame.isna().sum().sum()),
        "duplicate_rows": int(frame.duplicated().sum()),
        "outliers_iqr": outliers,
        "numeric_summary": _records(numeric.describe().transpose().reset_index().rename(columns={"index": "column"})) if len(numeric.columns) else [],
    }


def clean_dataframe(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Apply only high-confidence date/currency normalization and report each changed column."""
    cleaned = frame.copy(deep=True)
    changes: list[dict[str, str]] = []
    for column in list(cleaned.columns):
        series = cleaned[column]
        if not (pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series)):
            continue
        nonnull = series.dropna()
        if nonnull.empty:
            continue
        name = str(column)

        if _DATE_HINT.search(name):
            parsed = pd.to_datetime(series, errors="coerce", dayfirst=True)
            success = int(parsed.notna().sum())
            if success and success / len(nonnull) >= 0.8:
                cleaned[column] = parsed
                changes.append({"column": name, "action": "Parsed recognizable values as dates (day-first where ambiguous)."})
                continue

        currency_marked = nonnull.astype(str).str.contains(_CURRENCY_MARK, regex=True).mean() >= 0.5
        if _CURRENCY_HINT.search(name) or currency_marked:
            parsed = series.map(_parse_number)
            success = int(parsed.notna().sum())
            if success and success / len(nonnull) >= 0.8:
                cleaned[column] = parsed
                changes.append({"column": name, "action": "Normalized currency-like strings to numeric values; see source workbook for original formatting."})

    before = int(frame.duplicated().sum())
    headline = f"{len(cleaned):,} rows × {len(cleaned.columns):,} columns; {int(cleaned.isna().sum().sum()):,} missing cells; {before:,} exact duplicate rows."
    if not changes:
        changes_summary = "No automatic data transformations were applied."
    else:
        changes_summary = f"Applied {len(changes)} explicitly listed high-confidence normalization(s)."
    return cleaned, {
        "headline": headline,
        "changes": changes,
        "changes_summary": changes_summary,
        "raw": profile_dataframe(frame),
        "cleaned": profile_dataframe(cleaned),
    }


def render_report(report: dict[str, Any], output: str | Path | None = None) -> str:
    """Render a quality report as readable JSON and optionally save it."""
    text = json.dumps(report, ensure_ascii=False, indent=2, default=_json_default)
    if output is not None:
        Path(output).write_text(text + "\n", encoding="utf-8")
    return text


def _parse_number(value: Any) -> float | None:
    if pd.isna(value):
        return None
    text = str(value).strip()
    if not text:
        return None
    negative = text.startswith("(") and text.endswith(")")
    text = re.sub(r"[^0-9,.-]", "", text)
    if not text or text in {"-", ".", ","}:
        return None
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        if re.fullmatch(r"-?\d{1,3}(,\d{3})+", text):
            text = text.replace(",", "")
        else:
            text = text.replace(",", ".")
    try:
        result = float(text)
        return -result if negative else result
    except ValueError:
        return None


def _records(frame: pd.DataFrame) -> list[dict[str, Any]]:
    return frame.replace({np.nan: None}).to_dict(orient="records")


def _json_default(value: Any) -> Any:
    if isinstance(value, (pd.Timestamp, datetime, date)):
        return value.isoformat()
    if isinstance(value, np.generic):
        return value.item()
    if pd.isna(value):
        return None
    return str(value)
