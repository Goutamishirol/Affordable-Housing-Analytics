"""Clean OECD Affordable Housing Database workbooks into analysis-ready CSVs.

The OECD workbooks are publication-style Excel files, not one consistent
database export. This script extracts country-level observations from every
workbook, standardizes key fields, validates the results, and writes clean
long-format outputs for EDA, SQL, and Power BI.
"""
from __future__ import annotations
from parser import (
    detect_sheet_layout,
    extract_matrix_sheet,
    extract_policy_sheet,
)


import csv
import re
import unicodedata
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = PROJECT_ROOT / "Dataset"
RAW_DATA_DIR = DATASET_DIR / "raw"
PROCESSED_DATA_DIR = DATASET_DIR / "processed"
MANIFEST_PATH = DATASET_DIR / "data_source_manifest.csv"

MASTER_OUTPUT_PATH = PROCESSED_DATA_DIR / "master_oecd_affordable_housing.csv"
COUNTRY_OUTPUT_PATH = PROCESSED_DATA_DIR / "dim_country.csv"
INDICATOR_OUTPUT_PATH = PROCESSED_DATA_DIR / "dim_indicator.csv"
SHEET_SUMMARY_OUTPUT_PATH = PROCESSED_DATA_DIR / "sheet_extraction_summary.csv"
VALIDATION_OUTPUT_PATH = PROCESSED_DATA_DIR / "cleaning_validation_report.csv"

MISSING_TOKENS = {"", "..", "...", "na", "n/a", "nan", "none", "not available"}
NOTE_PREFIXES = (
    "note",
    "notes",
    "source",
    "disclaimer",
    "please cite",
    "the statistical data",
)

COUNTRY_ALIASES = {
    "australia": "Australia",
    "austria": "Austria",
    "belgium": "Belgium",
    "brazil": "Brazil",
    "bulgaria": "Bulgaria",
    "canada": "Canada",
    "chile": "Chile",
    "china": "China",
    "colombia": "Colombia",
    "costa rica": "Costa Rica",
    "croatia": "Croatia",
    "cyprus": "Cyprus",
    "czech republic": "Czechia",
    "czechia": "Czechia",
    "denmark": "Denmark",
    "estonia": "Estonia",
    "finland": "Finland",
    "france": "France",
    "germany": "Germany",
    "greece": "Greece",
    "hungary": "Hungary",
    "iceland": "Iceland",
    "india": "India",
    "indonesia": "Indonesia",
    "ireland": "Ireland",
    "israel": "Israel",
    "italy": "Italy",
    "japan": "Japan",
    "korea": "Korea",
    "latvia": "Latvia",
    "lithuania": "Lithuania",
    "luxembourg": "Luxembourg",
    "malta": "Malta",
    "mexico": "Mexico",
    "netherlands": "Netherlands",
    "new zealand": "New Zealand",
    "norway": "Norway",
    "peru": "Peru",
    "poland": "Poland",
    "portugal": "Portugal",
    "romania": "Romania",
    "slovak republic": "Slovak Republic",
    "slovakia": "Slovak Republic",
    "slovenia": "Slovenia",
    "south africa": "South Africa",
    "spain": "Spain",
    "sweden": "Sweden",
    "switzerland": "Switzerland",
    "turkey": "Turkiye",
    "turkiye": "Turkiye",
    "united kingdom": "United Kingdom",
    "uk": "United Kingdom",
    "united states": "United States",
    "united states of america": "United States",
    "usa": "United States",
    "eu": "EU",
    "european union": "EU",
    "euro area": "Euro Area",
    "ea": "Euro Area",
    "oecd": "OECD",
    "oecd average": "OECD",
}

COUNTRY_CODES = {
    "Australia": "AUS",
    "Austria": "AUT",
    "Belgium": "BEL",
    "Brazil": "BRA",
    "Bulgaria": "BGR",
    "Canada": "CAN",
    "Chile": "CHL",
    "China": "CHN",
    "Colombia": "COL",
    "Costa Rica": "CRI",
    "Croatia": "HRV",
    "Cyprus": "CYP",
    "Czechia": "CZE",
    "Denmark": "DNK",
    "Estonia": "EST",
    "EU": "EU",
    "Euro Area": "EA",
    "Finland": "FIN",
    "France": "FRA",
    "Germany": "DEU",
    "Greece": "GRC",
    "Hungary": "HUN",
    "Iceland": "ISL",
    "India": "IND",
    "Indonesia": "IDN",
    "Ireland": "IRL",
    "Israel": "ISR",
    "Italy": "ITA",
    "Japan": "JPN",
    "Korea": "KOR",
    "Latvia": "LVA",
    "Lithuania": "LTU",
    "Luxembourg": "LUX",
    "Malta": "MLT",
    "Mexico": "MEX",
    "Netherlands": "NLD",
    "New Zealand": "NZL",
    "Norway": "NOR",
    "OECD": "OECD",
    "Peru": "PER",
    "Poland": "POL",
    "Portugal": "PRT",
    "Romania": "ROU",
    "Slovak Republic": "SVK",
    "Slovenia": "SVN",
    "South Africa": "ZAF",
    "Spain": "ESP",
    "Sweden": "SWE",
    "Switzerland": "CHE",
    "Turkiye": "TUR",
    "United Kingdom": "GBR",
    "United States": "USA",
}


def read_manifest(path: Path) -> pd.DataFrame:
    """Load and validate the source manifest."""
    manifest = pd.read_csv(path)
    required_columns = {
        "indicator_code",
        "dimension",
        "theme",
        "title",
        "file_name",
        "source_url",
        "business_meaning",
    }
    missing_columns = required_columns.difference(manifest.columns)
    if missing_columns:
        raise ValueError(f"Manifest missing columns: {sorted(missing_columns)}")
    return manifest


def clean_text(value: Any) -> str | None:
    """Normalize text cells and standard missing tokens."""
    if value is None:
        return None
    text = str(value).replace("\xa0", " ").strip()
    text = re.sub(r"\s+", " ", text)
    if text.lower() in MISSING_TOKENS:
        return None
    return text


def lookup_key(value: str) -> str:
    """Create an accent-insensitive lookup key."""
    normalized = unicodedata.normalize("NFKD", value)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    return ascii_text.casefold()


def canonical_country(value: Any) -> str | None:
    """Return a canonical country or aggregate name when a cell is a country."""
    text = clean_text(value)
    if text is None:
        return None
    text = re.sub(r"\(\d+\)$", "", text).strip()
    text = re.sub(r"[^\w\s().'-]+$", "", text).strip()
    return COUNTRY_ALIASES.get(lookup_key(text))


def is_note_text(value: Any) -> bool:
    """Identify notes and source text that should not be treated as data."""
    text = clean_text(value)
    if text is None:
        return False
    return text.casefold().startswith(NOTE_PREFIXES)


def parse_numeric(value: Any) -> float | None:
    """Convert Excel or string values to numeric values when possible."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float, np.integer, np.floating)):
        if pd.isna(value):
            return None
        return float(value)
    text = clean_text(value)
    if text is None:
        return None
    cleaned = text.replace(",", "").replace("%", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def extract_period(text: str | None) -> str | None:
    """Extract a year or quarter period from text."""
    if not text:
        return None
    quarter_match = re.search(r"\b(?:19|20)\d{2}[- ]?Q[1-4]\b", text)
    if quarter_match:
        return quarter_match.group(0).replace(" ", "-")
    years = re.findall(r"\b(?:19|20)\d{2}\b", text)
    if years:
        return max(years)
    return None


def extract_year(period: str | None) -> int | None:
    """Extract integer year from a period label."""
    if period is None:
        return None
    match = re.search(r"\b(?:19|20)\d{2}\b", period)
    if match:
        return int(match.group(0))
    return None


def is_percent_context(*parts: str | None) -> bool:
    """Detect whether an observation is a percentage metric."""
    text = " ".join(part for part in parts if part).casefold()
    percent_terms = ["%", "percent", "percentage", "share", "rate", "as a proportion"]
    return any(term in text for term in percent_terms)


def standardize_percent(numeric_value: float | None, is_percent_metric: bool) -> float | None:
    """Convert percentage shares to a 0-100 scale when source stores 0-1."""
    if numeric_value is None:
        return None
    if is_percent_metric and abs(numeric_value) <= 1:
        return numeric_value * 100
    return numeric_value


def is_header_candidate(value: Any) -> bool:
    """Return whether a cell is likely to describe a column."""
    text = clean_text(value)
    if text is None or canonical_country(text) or is_note_text(text):
        return False

    if extract_period(text):
        return True

    numeric_value = parse_numeric(text)
    if numeric_value is not None:
        return False

    return True


def first_non_empty_strings(values: list[list[Any]], limit: int = 3) -> list[str]:
    """Capture title and subtitle-like text from the top of a sheet."""
    strings: list[str] = []
    for row in values[:8]:
        for cell in row:
            text = clean_text(cell)
            if text and not canonical_country(text) and not is_note_text(text):
                strings.append(text)
                if len(strings) == limit:
                    return strings
    return strings


def nearest_header(values: list[list[Any]], row_index: int, column_index: int) -> str:
    """Find a useful header above a data cell."""
    header_parts: list[str] = []
    start_row = max(0, row_index - 12)
    for candidate_row in range(start_row, row_index):
        if column_index >= len(values[candidate_row]):
            continue
        cell = values[candidate_row][column_index]
        if is_header_candidate(cell):
            header_parts.append(clean_text(cell) or "")
    if header_parts:
        return " | ".join(dict.fromkeys(header_parts[-3:]))
    return f"Column {get_column_letter(column_index + 1)}"


def find_country_in_row(row: list[Any]) -> tuple[str | None, int | None]:
    """Find the first country-like cell in a row."""
    for column_index, cell in enumerate(row):
        country = canonical_country(cell)
        if country:
            return country, column_index
    return None, None


def extract_sheet_observations(
    workbook_path: Path,
    indicator_metadata: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract cleaned observations from one workbook."""
    workbook = load_workbook(workbook_path, read_only=True, data_only=True)
    observations: list[dict[str, Any]] = []
    summary_rows: list[dict[str, Any]] = []

    for worksheet in workbook.worksheets:
        values = [list(row) for row in worksheet.iter_rows(values_only=True)]
        layout = detect_sheet_layout(values)

        print(f"{workbook_path.name} | {worksheet.title} -> {layout}")
        title_parts = first_non_empty_strings(values)
        sheet_title = title_parts[0] if title_parts else worksheet.title
        sheet_subtitle = title_parts[1] if len(title_parts) > 1 else None
        sheet_context = " ".join(part for part in [sheet_title, sheet_subtitle] if part)
        last_country: str | None = None
        last_country_row: int | None = None
        extracted_from_sheet = 0

        for row_index, row in enumerate(values):
            country, country_column = find_country_in_row(row)
            country_was_filled = False

            if country is None and last_country and last_country_row is not None:
                first_text = next((clean_text(cell) for cell in row if clean_text(cell)), None)
                close_to_previous_country = row_index - last_country_row <= 12
                if first_text and not is_note_text(first_text) and close_to_previous_country:
                    country = last_country
                    country_column = -1
                    country_was_filled = True

            if country is None or country_column is None:
                continue

            if not country_was_filled:
                last_country = country
                last_country_row = row_index

            for column_index, cell in enumerate(row):
                if column_index <= country_column:
                    continue
                value_text = clean_text(cell)
                if value_text is None or canonical_country(value_text) or is_note_text(value_text):
                    continue

                numeric_value = parse_numeric(cell)
                header = nearest_header(values, row_index, column_index)
                period = (
                    extract_period(header)
                    or extract_period(value_text)
                    or extract_period(sheet_context)
                )
                year = extract_year(period)
                percent_metric = is_percent_context(header, sheet_context)
                standardized_value = standardize_percent(numeric_value, percent_metric)
                value_type = "numeric" if numeric_value is not None else "text"

                observations.append(
                    {
                        "indicator_code": indicator_metadata["indicator_code"],
                        "indicator_name": indicator_metadata["title"],
                        "dimension": indicator_metadata["dimension"],
                        "theme": indicator_metadata["theme"],
                        "workbook": workbook_path.name,
                        "sheet_name": worksheet.title,
                        "sheet_title": sheet_title,
                        "sheet_subtitle": sheet_subtitle,
                        "country_name": country,
                        "country_code": COUNTRY_CODES.get(country),
                        "year": year,
                        "period": period,
                        "attribute": header,
                        "value_text": value_text,
                        "numeric_value": numeric_value,
                        "standardized_value": standardized_value,
                        "value_type": value_type,
                        "is_percent_metric": percent_metric,
                        "country_was_forward_filled": country_was_filled,
                        "source_row": row_index + 1,
                        "source_column": get_column_letter(column_index + 1),
                    }
                )
                extracted_from_sheet += 1

        summary_rows.append(
            {
                "workbook": workbook_path.name,
                "indicator_code": indicator_metadata["indicator_code"],
                "sheet_name": worksheet.title,
                "sheet_title": sheet_title,
                "max_row": worksheet.max_row,
                "max_column": worksheet.max_column,
                "observations_extracted": extracted_from_sheet,
            }
        )

    return observations, summary_rows


def build_master_dataset(manifest: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Extract and combine observations from all raw OECD workbooks."""
    all_observations: list[dict[str, Any]] = []
    all_sheet_summaries: list[dict[str, Any]] = []

    for metadata in manifest.to_dict("records"):
        workbook_path = RAW_DATA_DIR / metadata["file_name"]
        if not workbook_path.exists():
            raise FileNotFoundError(f"Missing raw workbook: {workbook_path}")
        observations, summary_rows = extract_sheet_observations(workbook_path, metadata)
        all_observations.extend(observations)
        all_sheet_summaries.extend(summary_rows)

    return pd.DataFrame(all_observations), pd.DataFrame(all_sheet_summaries)


def clean_master_dataset(master: pd.DataFrame) -> pd.DataFrame:
    """Apply final type fixes, duplicate removal, and sorting."""
    if master.empty:
        raise ValueError("No observations were extracted from the raw workbooks.")

    master = master.drop_duplicates(
        subset=[
            "indicator_code",
            "workbook",
            "sheet_name",
            "country_name",
            "attribute",
            "value_text",
            "source_row",
            "source_column",
        ]
    ).copy()
    master["year"] = pd.to_numeric(master["year"], errors="coerce").astype("Int64")
    master["numeric_value"] = pd.to_numeric(master["numeric_value"], errors="coerce")
    master["standardized_value"] = pd.to_numeric(master["standardized_value"], errors="coerce")

    text_columns = [
        "indicator_code",
        "indicator_name",
        "dimension",
        "theme",
        "workbook",
        "sheet_name",
        "country_name",
        "country_code",
        "period",
        "attribute",
        "value_text",
        "value_type",
        "source_column",
    ]
    for column in text_columns:
        master[column] = master[column].astype("string")

    sort_columns = [
        "dimension",
        "indicator_code",
        "country_name",
        "year",
        "sheet_name",
        "source_row",
        "source_column",
    ]
    return master.sort_values(sort_columns, na_position="last").reset_index(drop=True)


def build_country_dimension(master: pd.DataFrame) -> pd.DataFrame:
    """Create a country dimension table for SQL and Power BI."""
    countries = (
        master[["country_code", "country_name"]]
        .drop_duplicates()
        .sort_values(["country_name"])
        .reset_index(drop=True)
    )
    countries["is_aggregate"] = countries["country_name"].isin(["EU", "OECD", "Euro Area"])
    return countries


def build_indicator_dimension(manifest: pd.DataFrame) -> pd.DataFrame:
    """Create an indicator dimension table from the manifest."""
    columns = [
        "indicator_code",
        "title",
        "dimension",
        "theme",
        "business_meaning",
        "file_name",
        "source_url",
    ]
    return manifest[columns].rename(columns={"title": "indicator_name"})


def write_validation_report(
    master: pd.DataFrame,
    manifest: pd.DataFrame,
    sheet_summary: pd.DataFrame,
    output_path: Path,
) -> pd.DataFrame:
    """Write high-level validation checks for the cleaning process."""
    percent_scaled_rows = int(
        (
            master["is_percent_metric"]
            & master["numeric_value"].notna()
            & (master["numeric_value"].abs() <= 1)
        ).sum()
    )
    duplicate_business_keys = int(
        master.duplicated(
            subset=["indicator_code", "country_name", "year", "attribute", "value_text"],
            keep=False,
        ).sum()
    )
    checks = [
        ("manifest_indicators", len(manifest)),
        ("raw_workbooks_expected", len(manifest)),
        ("raw_workbooks_available", len(list(RAW_DATA_DIR.glob("*.xlsx")))),
        ("sheets_profiled", len(sheet_summary)),
        ("sheets_with_observations", int((sheet_summary["observations_extracted"] > 0).sum())),
        ("master_rows", len(master)),
        ("numeric_observation_rows", int((master["value_type"] == "numeric").sum())),
        ("text_observation_rows", int((master["value_type"] == "text").sum())),
        ("countries_or_aggregates", master["country_name"].nunique()),
        ("indicators_extracted", master["indicator_code"].nunique()),
        ("rows_missing_country_code", int(master["country_code"].isna().sum())),
        ("rows_missing_year", int(master["year"].isna().sum())),
        ("percent_rows_scaled_from_decimal", percent_scaled_rows),
        ("potential_duplicate_business_keys", duplicate_business_keys),
    ]
    report = pd.DataFrame(checks, columns=["check_name", "check_value"])
    report.to_csv(output_path, index=False)
    return report


def write_outputs(
    master: pd.DataFrame,
    manifest: pd.DataFrame,
    sheet_summary: pd.DataFrame,
) -> pd.DataFrame:
    """Write cleaned CSV outputs."""
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    country_dimension = build_country_dimension(master)
    indicator_dimension = build_indicator_dimension(manifest)

    master.to_csv(MASTER_OUTPUT_PATH, index=False, quoting=csv.QUOTE_MINIMAL)
    country_dimension.to_csv(COUNTRY_OUTPUT_PATH, index=False)
    indicator_dimension.to_csv(INDICATOR_OUTPUT_PATH, index=False)
    sheet_summary.to_csv(SHEET_SUMMARY_OUTPUT_PATH, index=False)
    return write_validation_report(master, manifest, sheet_summary, VALIDATION_OUTPUT_PATH)


def main() -> None:
    """Run the full Step 2 cleaning workflow."""
    manifest = read_manifest(MANIFEST_PATH)
    master, sheet_summary = build_master_dataset(manifest)
    cleaned_master = clean_master_dataset(master)
    validation_report = write_outputs(cleaned_master, manifest, sheet_summary)

    print(f"Wrote master dataset: {MASTER_OUTPUT_PATH}")
    print(f"Rows: {len(cleaned_master):,}")
    print(f"Countries/aggregates: {cleaned_master['country_name'].nunique():,}")
    print(f"Indicators: {cleaned_master['indicator_code'].nunique():,}")
    print("Validation summary:")
    print(validation_report.to_string(index=False))


if __name__ == "__main__":
    main()
