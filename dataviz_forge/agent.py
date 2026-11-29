"""High-level DataViz Forge orchestration API."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from dataviz_forge.dashboard import build_dashboard
from dataviz_forge.ingestion import list_sheets, load_spreadsheet
from dataviz_forge.profiling import clean_dataframe, render_report
from dataviz_forge.spreadsheet import reformat_spreadsheet


class DataVizForge:
    """Coordinate spreadsheet ingestion, quality analysis, and artifact creation."""

    def __init__(self, source: str | Path, sheet: str | int | None = None) -> None:
        self.source = str(source)
        self.sheet = sheet
        self.available_sheets = list_sheets(source) if not str(source).startswith(("http://", "https://")) else []
        self.raw_frame = load_spreadsheet(source, sheet=sheet)
        self.frame, self.quality_report = clean_dataframe(self.raw_frame)

    @property
    def dataframe(self) -> pd.DataFrame:
        """Return a defensive copy of the normalized data."""
        return self.frame.copy(deep=True)

    def save_quality_report(self, output: str | Path) -> Path:
        """Write the JSON data-quality report."""
        target = Path(output).expanduser()
        if not self.source.startswith(("http://", "https://")) and Path(self.source).expanduser().resolve() == target.resolve():
            raise ValueError("Output path must differ from the input; the original is never overwritten.")
        target.parent.mkdir(parents=True, exist_ok=True)
        render_report(self.quality_report, target)
        return target

    def make_dashboard(self, output: str | Path, theme: str | Path | dict[str, Any] | None = None, animated: bool = False) -> Path:
        """Create a standalone dashboard using the normalized data."""
        target = Path(output).expanduser()
        if not self.source.startswith(("http://", "https://")) and Path(self.source).expanduser().resolve() == target.resolve():
            raise ValueError("Output path must differ from the input; the original is never overwritten.")
        return build_dashboard(self.frame, target, source_name=self.source, theme=theme, animated=animated)

    def reformat(self, output: str | Path, preset: str = "modern") -> Path:
        """Create a styled workbook copy without changing the source."""
        if self.source.startswith(("http://", "https://")):
            raise ValueError("Remote Google Sheets sources must be exported to XLSX before reformatting.")
        return reformat_spreadsheet(self.source, output, self.sheet, preset)
