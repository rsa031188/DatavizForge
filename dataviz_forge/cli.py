"""Command-line interface for DataViz Forge."""

from __future__ import annotations

from pathlib import Path

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from dataviz_forge.agent import DataVizForge
from dataviz_forge.profiling import render_report
from dataviz_forge.spreadsheet import reformat_spreadsheet

console = Console()


@click.group()
@click.version_option(package_name="dataviz-forge")
def main() -> None:
    """Transform spreadsheets into interactive dashboards and polished workbooks."""


@main.command("dashboard")
@click.argument("file")
@click.option("-o", "output", type=click.Path(path_type=Path), default=Path("out/dashboard.html"), show_default=True)
@click.option("-s", "sheet", help="Worksheet name or zero-based index (default: first worksheet).")
@click.option("-t", "theme", default="modern", show_default=True, help="Theme name or path to a theme JSON file.")
@click.option("--animated/--no-animated", default=False, help="Enable chart entrance animation (enabled by default in the theme).")
def dashboard_command(file: str, output: Path, sheet: str | None, theme: str, animated: bool) -> None:
    """Build a standalone HTML dashboard from FILE."""
    _run_dashboard(file, output, _parse_sheet(sheet), theme, animated)


@main.command("respread")
@click.argument("file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("-o", "output", type=click.Path(path_type=Path), default=Path("out/formatted.xlsx"), show_default=True)
@click.option("-s", "sheet", help="Worksheet name or zero-based index (default: active worksheet).")
@click.option("--preset", type=click.Choice(["modern", "mono", "gov"]), default="modern", show_default=True)
def respread_command(file: Path, output: Path, sheet: str | None, preset: str) -> None:
    """Create a reformatted copy of an XLSX or XLSM workbook."""
    try:
        with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
            progress.add_task("Formatting a safe copy of the workbook…", total=None)
            result = reformat_spreadsheet(file, output, _parse_sheet(sheet), preset)
        console.print(f"[green]Formatted workbook:[/green] {result}")
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@main.command("forge")
@click.argument("file")
@click.option("-o", "output_dir", type=click.Path(path_type=Path, file_okay=False), default=Path("out"), show_default=True)
@click.option("-s", "sheet", help="Worksheet name or zero-based index (default: first worksheet).")
@click.option("--both", is_flag=True, help="Create both an HTML dashboard and a formatted workbook copy.")
@click.option("--animated/--no-animated", default=False, help="Enable chart entrance animation (enabled by default in the theme).")
@click.option("--preset", type=click.Choice(["modern", "mono", "gov"]), default="modern", show_default=True)
@click.option("-t", "theme", default="modern", show_default=True, help="Dashboard theme name or theme JSON path.")
def forge_command(file: str, output_dir: Path, sheet: str | None, both: bool, animated: bool, preset: str, theme: str) -> None:
    """Run the full ingest, quality, and delivery pipeline."""
    try:
        if both and Path(file).suffix.lower() not in {".xlsx", ".xlsm"}:
            raise click.ClickException("The --both workbook output currently requires an .xlsx or .xlsm input.")
        stem = Path(file).stem if not file.startswith(("http://", "https://")) else "spreadsheet"
        report_path = output_dir / "quality_report.json"
        dashboard_path = output_dir / f"{stem}_dashboard.html"
        generated_paths = [report_path, dashboard_path]
        if both:
            workbook_suffix = ".xlsm" if Path(file).suffix.lower() == ".xlsm" else ".xlsx"
            generated_paths.append(output_dir / f"{stem}_formatted{workbook_suffix}")
        resolved_outputs = [path.expanduser().resolve() for path in generated_paths]
        if len(set(resolved_outputs)) != len(resolved_outputs):
            raise click.ClickException("Generated output paths must be distinct.")
        if not file.startswith(("http://", "https://")) and Path(file).expanduser().resolve() in resolved_outputs:
            raise click.ClickException("Output path must differ from the input; the original is never overwritten.")
        output_dir.mkdir(parents=True, exist_ok=True)
        with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
            progress.add_task("Reading and profiling the spreadsheet…", total=None)
            forge = DataVizForge(file, _parse_sheet(sheet))
        _warn_multiple_sheets(forge.available_sheets, sheet)
        render_report(forge.quality_report, report_path)
        with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
            progress.add_task("Rendering the offline dashboard…", total=None)
            forge.make_dashboard(dashboard_path, theme=theme, animated=animated)
        console.print(f"[green]Dashboard:[/green] {dashboard_path}")
        if both:
            workbook_suffix = ".xlsm" if Path(file).suffix.lower() == ".xlsm" else ".xlsx"
            workbook_path = output_dir / f"{stem}_formatted{workbook_suffix}"
            formatted = reformat_spreadsheet(file, workbook_path, _parse_sheet(sheet), preset)
            console.print(f"[green]Formatted workbook copy:[/green] {formatted}")
        console.print(f"[green]Quality report:[/green] {report_path}")
        console.print(forge.quality_report["headline"])
    except click.ClickException:
        raise
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


def _run_dashboard(file: str, output: Path, sheet: str | int | None, theme: str, animated: bool) -> None:
    report_path = output.parent / "quality_report.json"
    resolved = [output.expanduser().resolve(), report_path.expanduser().resolve()]
    if len(set(resolved)) != len(resolved):
        raise click.ClickException("Dashboard and quality report output paths must be different.")
    if not file.startswith(("http://", "https://")) and Path(file).expanduser().resolve() in resolved:
        raise click.ClickException("Output path must differ from the input; the original is never overwritten.")
    try:
        with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
            progress.add_task("Reading, profiling, and generating the dashboard…", total=None)
            forge = DataVizForge(file, sheet)
            output.parent.mkdir(parents=True, exist_ok=True)
            forge.make_dashboard(output, theme=theme, animated=animated)
            render_report(forge.quality_report, report_path)
        _warn_multiple_sheets(forge.available_sheets, str(sheet) if sheet is not None else None)
        console.print(f"[green]Dashboard:[/green] {output}")
        console.print(f"[green]Quality report:[/green] {report_path}")
        console.print(forge.quality_report["headline"])
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


def _parse_sheet(value: str | None) -> str | int | None:
    if value is None:
        return None
    return int(value) if value.isdigit() else value


def _warn_multiple_sheets(names: list[str], selected: str | None) -> None:
    if len(names) > 1 and selected is None:
        console.print(f"[yellow]This workbook has {len(names)} sheets; using the first sheet ({names[0]!r}). Use -s to select another.[/yellow]")


if __name__ == "__main__":
    main()
