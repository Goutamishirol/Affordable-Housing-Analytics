"""Profile raw OECD Affordable Housing workbooks for Step 1.

The raw files are publication-style Excel workbooks, so this script creates a
sheet-level inventory before we decide how to clean and normalize them.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from openpyxl import load_workbook


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "Dataset" / "raw"
OUTPUT_PATH = PROJECT_ROOT / "Dataset" / "workbook_sheet_inventory.csv"


def first_non_empty_row(values: list[list[Any]]) -> int | None:
    """Return the first row index that contains at least one value."""
    for index, row in enumerate(values, start=1):
        if any(cell not in (None, "") for cell in row):
            return index
    return None


def non_empty_cell_count(values: list[list[Any]]) -> int:
    """Count cells that contain usable values."""
    return sum(
        1
        for row in values
        for cell in row
        if cell not in (None, "")
    )


def profile_workbook(path: Path) -> list[dict[str, Any]]:
    """Return sheet-level metadata for one workbook."""
    workbook = load_workbook(path, read_only=True, data_only=True)
    rows: list[dict[str, Any]] = []

    for sheet in workbook.worksheets:
        values = list(sheet.iter_rows(values_only=True))
        rows.append(
            {
                "workbook": path.name,
                "sheet_name": sheet.title,
                "max_row": sheet.max_row,
                "max_column": sheet.max_column,
                "first_non_empty_row": first_non_empty_row(values),
                "non_empty_cells": non_empty_cell_count(values),
            }
        )

    return rows


def write_inventory(rows: list[dict[str, Any]], output_path: Path) -> None:
    """Write workbook metadata to CSV."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "workbook",
        "sheet_name",
        "max_row",
        "max_column",
        "first_non_empty_row",
        "non_empty_cells",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    """Profile every workbook in the raw data folder."""
    all_rows: list[dict[str, Any]] = []

    for path in sorted(RAW_DATA_DIR.glob("*.xlsx")):
        all_rows.extend(profile_workbook(path))

    write_inventory(all_rows, OUTPUT_PATH)
    print(f"Wrote {len(all_rows)} sheet profiles to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
