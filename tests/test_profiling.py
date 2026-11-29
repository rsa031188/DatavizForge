import json

import pandas as pd

from dataviz_forge.profiling import clean_dataframe, profile_dataframe, render_report


def test_profile_counts_nulls_duplicates_and_iqr_outliers() -> None:
    frame = pd.DataFrame({"score": [1, 2, 2, 3, 4, 100], "note": ["a", "b", "b", None, "e", "f"]})
    result = profile_dataframe(frame)
    assert result["shape"] == {"rows": 6, "columns": 2}
    assert result["null_cells"] == 1
    assert result["duplicate_rows"] == 1
    assert result["outliers_iqr"]["score"] >= 1


def test_cleaning_lists_each_applied_normalization() -> None:
    frame = pd.DataFrame({"Date": ["31/01/2024", "01/02/2024"], "Revenue": ["R$ 1.234,50", "R$ 2.000,00"]})
    cleaned, report = clean_dataframe(frame)
    assert pd.api.types.is_datetime64_any_dtype(cleaned["Date"])
    assert cleaned["Revenue"].tolist() == [1234.5, 2000.0]
    assert len(report["changes"]) == 2
    assert "2 explicitly listed" in report["changes_summary"]


def test_cleaning_leaves_ambiguous_columns_unchanged() -> None:
    frame = pd.DataFrame({"comment": ["01/02", "maybe", "later"]})
    cleaned, report = clean_dataframe(frame)
    assert cleaned.equals(frame)
    assert report["changes"] == []
    assert "No automatic" in report["changes_summary"]


def test_report_writes_valid_json(tmp_path) -> None:
    _, report = clean_dataframe(pd.DataFrame({"x": [1, None, 3]}))
    output = tmp_path / "quality.json"
    rendered = render_report(report, output)
    assert json.loads(output.read_text(encoding="utf-8")) == json.loads(rendered)
