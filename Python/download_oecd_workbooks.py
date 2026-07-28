"""Download OECD Affordable Housing Database workbooks.

The source manifest is the single source of truth for indicator titles,
file names, and URLs. This script keeps data collection repeatable.
"""

from __future__ import annotations

import csv
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlretrieve


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = PROJECT_ROOT / "Dataset" / "data_source_manifest.csv"
RAW_DATA_DIR = PROJECT_ROOT / "Dataset" / "raw"


def read_manifest(manifest_path: Path) -> list[dict[str, str]]:
    """Read the dataset source manifest."""
    with manifest_path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def download_file(url: str, output_path: Path) -> bool:
    """Download a single file and return whether it succeeded."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        urlretrieve(url, output_path)
    except (HTTPError, URLError, TimeoutError) as error:
        print(f"FAILED: {output_path.name} :: {error}")
        return False

    print(f"Downloaded: {output_path.name}")
    return True


def main() -> None:
    """Download every workbook listed in the source manifest."""
    rows = read_manifest(MANIFEST_PATH)
    success_count = 0

    for row in rows:
        output_path = RAW_DATA_DIR / row["file_name"]
        if download_file(row["source_url"], output_path):
            success_count += 1

    print(f"Finished: {success_count}/{len(rows)} files downloaded.")


if __name__ == "__main__":
    main()
