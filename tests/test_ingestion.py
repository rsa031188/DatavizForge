from pathlib import Path

import pytest
from openpyxl import Workbook

from dataviz_forge.ingestion import list_sheets, load_spreadsheet


def test_load_csv_infers_delimiter(tmp_path: Path) -> None:
    source = tmp_path / "data.csv"
    source.write_text("name,amount\nAda,12\nLin,18\n", encoding="utf-8")
    frame = load_spreadsheet(source)
    assert frame.to_dict(orient="records") == [{"name": "Ada", "amount": 12}, {"name": "Lin", "amount": 18}]


def test_load_tsv(tmp_path: Path) -> None:
    source = tmp_path / "data.tsv"
    source.write_text("name\tamount\nAda\t12\n", encoding="utf-8")
    assert load_spreadsheet(source).iloc[0]["name"] == "Ada"


def test_list_sheets_and_select_named_sheet(tmp_path: Path) -> None:
    source = tmp_path / "multi.xlsx"
    workbook = Workbook()
    workbook.active.title = "Sales"
    workbook.active.append(["item", "qty"])
    workbook.active.append(["Book", 2])
    second = workbook.create_sheet("Returns")
    second.append(["item", "qty"])
    second.append(["Pen", 1])
    workbook.save(source)
    assert list_sheets(source) == ["Sales", "Returns"]
    assert load_spreadsheet(source, "Returns").iloc[0]["item"] == "Pen"


def test_missing_file_has_clear_error(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="does not exist"):
        load_spreadsheet(tmp_path / "missing.csv")
