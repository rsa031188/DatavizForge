"""Generate the example XLSX workbook used by DataViz Forge."""

from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill


def main() -> Path:
    random.seed(27)
    output = Path(__file__).with_name("sample_vendas.xlsx")
    workbook = Workbook()
    sales = workbook.active
    sales.title = "Sales"
    sales.append(["Date", "Region", "Product", "Units", "Revenue", "Salesperson"])
    regions = ["North", "South", "East", "West"]
    products = ["Atlas", "Beacon", "Cedar", "Drift"]
    people = ["Jordan Lee", "Casey Morgan", "Riley Chen", "Taylor Brooks"]
    start = date(2024, 1, 1)
    for index in range(48):
        units = random.randint(2, 35)
        sales.append([
            start + timedelta(days=index * 7),
            regions[index % len(regions)],
            products[(index * 3) % len(products)],
            units,
            round(units * random.uniform(22.5, 79.9), 2),
            people[index % len(people)],
        ])
    targets = workbook.create_sheet("Targets")
    targets.append(["Region", "Quarter", "Target"])
    for quarter in range(1, 5):
        for index, region in enumerate(regions):
            targets.append([region, f"Q{quarter}", 6500 + index * 875 + quarter * 250])
    for worksheet in workbook.worksheets:
        worksheet.freeze_panes = "A2"
        for cell in worksheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="3157D5")
    workbook.save(output)
    return output


if __name__ == "__main__":
    print(main())
