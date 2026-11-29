import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from dataviz_forge.agent import DataVizForge
from dataviz_forge.cli import main


def test_library_refuses_report_or_dashboard_path_equal_to_source(tmp_path: Path) -> None:
    source = tmp_path / "input.json"
    source.write_text('[{"amount": 3}]', encoding="utf-8")
    original = source.read_bytes()
    forge = DataVizForge(source)
    with pytest.raises(ValueError, match="never overwritten"):
        forge.save_quality_report(source)
    with pytest.raises(ValueError, match="never overwritten"):
        forge.make_dashboard(source)
    assert source.read_bytes() == original


def test_dashboard_command_refuses_report_path_collision(tmp_path: Path) -> None:
    source = tmp_path / "quality_report.json"
    source.write_text('[{"amount": 3}]', encoding="utf-8")
    original = source.read_bytes()
    result = CliRunner().invoke(main, ["dashboard", str(source), "-o", str(tmp_path / "dashboard.html")])
    assert result.exit_code != 0
    assert "never overwritten" in result.output
    assert source.read_bytes() == original


def test_forge_command_refuses_quality_report_path_collision(tmp_path: Path) -> None:
    source = tmp_path / "quality_report.json"
    source.write_text(json.dumps([{"amount": 3}]), encoding="utf-8")
    original = source.read_bytes()
    result = CliRunner().invoke(main, ["forge", str(source), "-o", str(tmp_path)])
    assert result.exit_code != 0
    assert "never overwritten" in result.output
    assert source.read_bytes() == original
