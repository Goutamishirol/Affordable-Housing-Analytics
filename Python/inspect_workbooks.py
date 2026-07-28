from pathlib import Path
from openpyxl import load_workbook

RAW_DIR = Path("Dataset/raw")

with open("workbook_preview.txt", "w", encoding="utf-8") as f:

    for file in sorted(RAW_DIR.glob("*.xlsx")):

        f.write("=" * 80 + "\n")
        f.write(file.name + "\n")

        wb = load_workbook(file, read_only=True, data_only=True)

        for sheet in wb.sheetnames:

            ws = wb[sheet]

            f.write(f"\nSheet: {sheet}\n")

            for row in ws.iter_rows(min_row=1, max_row=12, values_only=True):
                f.write(str(row) + "\n")

            break

        wb.close()