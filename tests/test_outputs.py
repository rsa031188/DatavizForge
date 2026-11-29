from pathlib import Path

import pandas as pd
import pytest
from openpyxl import Workbook, load_workbook

from dataviz_forge.dashboard import build_dashboard
from dataviz_forge.spreadsheet import reformat_spreadsheet


def test_dashboard_is_standalone_and_has_multiple_visualizations(tmp_path: Path) -> None:
    frame = pd.DataFrame({
        "Date": pd.to_datetime(["2024-01-01", "2024-02-01", "2024-03-01"]),
        "Region": ["East", "West", "East"],
        "Revenue": [10.5, 21.0, 15.0],
        "Units": [1, 2, 3],
    })
    output = build_dashboard(frame, tmp_path / "dashboard.html", "sample_vendas.xlsx")
    html = output.read_text(encoding="utf-8")
    assert html.count("<canvas") >= 3
    assert "new Chart(" in html
    assert "cdn.jsdelivr.net" not in html
    assert "Filter by Region" in html
    assert "<h1>Sample Sales</h1>" in html
    assert "sample_vendas.xlsx" in html


def test_reformat_creates_copy_and_preserves_formula(tmp_path: Path) -> None:
    source = tmp_path / "source.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["Category", "Amount"])
    sheet.append(["One", 5])
    sheet.append(["Two", 12])
    sheet["B4"] = "=SUM(B2:B3)"
    workbook.save(source)
    output = reformat_spreadsheet(source, tmp_path / "styled.xlsx", preset="modern")
    assert source.exists() and output.exists() and output != source
    result = load_workbook(output, data_only=False)
    assert result.active["B4"].value == "=SUM(B2:B3)"
    assert result.active.freeze_panes == "A2"
    assert result.active.auto_filter.ref is not None
    assert len(result.active._charts) == 1


def test_reformat_refuses_to_overwrite_source(tmp_path: Path) -> None:
    source = tmp_path / "source.xlsx"
    workbook = Workbook()
    workbook.save(source)
    with pytest.raises(ValueError, match="never overwritten"):
        reformat_spreadsheet(source, source)
