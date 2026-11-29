"""Self-contained interactive dashboard generation."""

from __future__ import annotations

import json
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from jinja2 import Environment, FileSystemLoader, select_autoescape


def build_dashboard(
    frame: pd.DataFrame,
    output: str | Path,
    source_name: str = "spreadsheet",
    theme: str | Path | dict[str, Any] | None = None,
    animated: bool = False,
) -> Path:
    """Render a single-file offline HTML dashboard with interactive charts and filters."""
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    data = frame.copy(deep=True)
    data.columns = [str(column) for column in data.columns]
    theme_data = _load_theme(theme)
    charts, filter_column = _chart_specs(data)
    records = _json_records(data)
    numeric = [str(column) for column in data.select_dtypes(include=[np.number]).columns]
    total_nulls = int(data.isna().sum().sum())
    duplicate_rows = int(data.duplicated().sum())
    kpis = [
        {"label": "Rows", "value": f"{len(data):,}", "note": "records in this view"},
        {"label": "Columns", "value": f"{len(data.columns):,}", "note": "fields available"},
        {"label": "Missing cells", "value": f"{total_nulls:,}", "note": "across all fields"},
    ]
    if numeric:
        kpis.append({"label": f"Total · {numeric[0]}", "value": _format_number(pd.to_numeric(data[numeric[0]], errors="coerce").sum()), "note": "sum of available values"})
    else:
        kpis.append({"label": "Exact duplicates", "value": f"{duplicate_rows:,}", "note": "identical rows detected"})

    template_dir = _template_directory()
    env = Environment(loader=FileSystemLoader(str(template_dir)), autoescape=select_autoescape(["html", "j2"]))
    template = env.get_template("dashboard.html.j2")
    css = (template_dir / "dashboard.css").read_text(encoding="utf-8")
    now = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    html = template.render(
        title=_display_title(source_name),
        source_name=source_name,
        generated_at=now,
        theme=theme_data,
        css=css,
        chart_js=_chart_library(),
        animation_duration=550 if animated else 280,
        records_json=json.dumps(records, ensure_ascii=False, separators=(",", ":"), default=_json_default).replace("</", "<\\/"),
        charts_json=json.dumps(charts, ensure_ascii=False, separators=(",", ":")),
        filter_column_json=json.dumps(filter_column, ensure_ascii=False),
        filter_column=filter_column,
        charts=charts,
        kpis=kpis[:6],
    )
    target.write_text(html, encoding="utf-8")
    return target


def _display_title(source_name: str) -> str:
    words = Path(source_name).stem.replace("_", " ").replace("-", " ").split()
    translations = {"vendas": "sales"}
    return " ".join(translations.get(word.lower(), word).title() for word in words) or "Spreadsheet overview"


def _chart_specs(frame: pd.DataFrame) -> tuple[list[dict[str, str]], str | None]:
    numeric = [str(column) for column in frame.select_dtypes(include=[np.number]).columns]
    dates = [str(column) for column in frame.columns if pd.api.types.is_datetime64_any_dtype(frame[column])]
    categorical = [
        str(column) for column in frame.columns
        if not pd.api.types.is_numeric_dtype(frame[column])
        and not pd.api.types.is_datetime64_any_dtype(frame[column])
        and frame[column].nunique(dropna=True) <= max(20, min(100, len(frame)))
    ]
    filter_column = next((column for column in categorical if frame[column].nunique(dropna=True) > 1), None)
    charts: list[dict[str, str]] = []
    if dates and numeric:
        charts.append({"kind": "trend", "category": dates[0], "value": numeric[0], "title": f"{numeric[0]} over time", "kicker": "TREND", "caption": "Sum by date"})
    if categorical:
        charts.append({"kind": "bar", "category": categorical[0], "value": numeric[0] if numeric else "", "title": f"{'Total ' + numeric[0] + ' by ' if numeric else 'Records by '}{categorical[0]}", "kicker": "COMPARISON", "caption": "Top categories"})
    if len(numeric) >= 2:
        charts.append({"kind": "scatter", "category": numeric[0], "value": numeric[1], "title": f"{numeric[0]} vs. {numeric[1]}", "kicker": "RELATIONSHIP", "caption": "Each point represents one row"})
    elif numeric:
        charts.append({"kind": "histogram", "category": "", "value": numeric[0], "title": f"Distribution of {numeric[0]}", "kicker": "DISTRIBUTION", "caption": "Value frequency"})
    if len(charts) < 3 and len(categorical) >= 2:
        charts.append({"kind": "pie", "category": categorical[1], "value": "", "title": f"Share by {categorical[1]}", "kicker": "COMPOSITION", "caption": "Row count by category"})
    if len(charts) < 3 and categorical and numeric and not any(chart["kind"] == "bar" for chart in charts):
        charts.append({"kind": "bar", "category": categorical[0], "value": numeric[0], "title": f"{numeric[0]} by {categorical[0]}", "kicker": "COMPARISON", "caption": "Top categories"})
    if len(charts) < 3 and numeric:
        extra = numeric[1] if len(numeric) > 1 else numeric[0]
        charts.append({"kind": "histogram", "category": "", "value": extra, "title": f"Distribution of {extra}", "kicker": "DISTRIBUTION", "caption": "Value frequency"})
    if len(charts) < 3 and categorical:
        charts.append({"kind": "pie", "category": categorical[-1], "value": "", "title": f"Records by {categorical[-1]}", "kicker": "COMPOSITION", "caption": "Share of rows"})
    while len(charts) < 3:
        charts.append({"kind": "bar", "category": "__rows__", "value": "", "title": "Row count", "kicker": "OVERVIEW", "caption": "Records in the dataset"})
    return charts[:4], filter_column


def _json_records(frame: pd.DataFrame) -> list[dict[str, Any]]:
    return frame.replace({np.nan: None}).to_dict(orient="records")


def _load_theme(theme: str | Path | dict[str, Any] | None) -> dict[str, Any]:
    if isinstance(theme, dict):
        return theme
    if theme is None or theme in {"default", "modern"}:
        theme_path = Path(__file__).parent / "themes" / "default.json"
    else:
        theme_path = Path(theme)
    return json.loads(theme_path.read_text(encoding="utf-8"))


def _template_directory() -> Path:
    candidates = [Path(__file__).parent.parent / "templates", Path(__file__).parent / "templates"]
    candidates.append(Path(sys.prefix) / "share" / "dataviz-forge" / "templates")
    for candidate in candidates:
        if (candidate / "dashboard.html.j2").is_file():
            return candidate
    raise FileNotFoundError("Dashboard templates were not found in the installation.")


def _chart_library() -> str:
    chart_path = Path(__file__).parent / "vendor" / "chart.umd.min.js"
    if not chart_path.is_file():
        raise FileNotFoundError("The bundled Chart.js library is missing from this installation.")
    return chart_path.read_text(encoding="utf-8")


def _format_number(value: Any) -> str:
    try:
        return f"{float(value):,.2f}".rstrip("0").rstrip(".")
    except (TypeError, ValueError):
        return str(value)


def _json_default(value: Any) -> Any:
    if isinstance(value, (pd.Timestamp, datetime, date)):
        return value.isoformat()
    if isinstance(value, np.generic):
        return value.item()
    if pd.isna(value):
        return None
    return str(value)
