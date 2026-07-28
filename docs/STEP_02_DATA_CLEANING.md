# Step 2 - Data Cleaning

## 1. Objective

Convert the OECD publication-style Excel workbooks into clean, analysis-ready CSV files for EDA, SQL, and Power BI.

This matters because the raw files are not one simple table. They contain chart sheets, appendix tables, policy text, footnotes, titles, merged layouts, and country-level values spread across different columns.

## 2. Explanation

In a company, analysts rarely receive perfect CSV files. A strong project shows that you can:

- Preserve raw data.
- Build repeatable cleaning code.
- Standardize country names.
- Fix numeric and percentage formats.
- Remove duplicate records.
- Create dimension tables.
- Validate the final dataset.

Recruiters look for this because it proves you understand the analytics lifecycle, not just dashboard design.

## 3. Folder/File To Create

Created:

- `Python/clean_oecd_affordable_housing.py`
- `docs/STEP_02_DATA_CLEANING.md`

Generated when the script runs:

- `Dataset/processed/master_oecd_affordable_housing.csv`
- `Dataset/processed/dim_country.csv`
- `Dataset/processed/dim_indicator.csv`
- `Dataset/processed/sheet_extraction_summary.csv`
- `Dataset/processed/cleaning_validation_report.csv`

## 4. Complete Code

The complete production script is stored in:

`Python/clean_oecd_affordable_housing.py`

Run it from the project folder:

```bash
python Python/clean_oecd_affordable_housing.py
```

If `python` is not available on your machine, use Python 3.11+ or the bundled Codex Python runtime.

## 5. Code Explanation

### Manifest Loading

The script reads `Dataset/data_source_manifest.csv`.

Why this matters: the manifest is our source of truth. It prevents hardcoding indicator names in multiple places and makes the project easier to audit.

### Workbook Loading

The script loops through every XLSX file in `Dataset/raw/` listed in the manifest.

Why this matters: loading multiple files programmatically demonstrates scalable data collection. In a company, you should not manually copy data from 27 Excel files.

### Country Standardization

Country names are normalized using a controlled mapping. Examples:

- `UK` becomes `United Kingdom`
- `USA` becomes `United States`
- `Turkey`, `Turkiye`, and the accented OECD spelling become `Turkiye`
- `Slovakia` becomes `Slovak Republic`

Why this matters: inconsistent country labels break joins, filters, and Power BI relationships.

### Missing Value Handling

Blank cells, `..`, `n/a`, and similar tokens are treated as missing values and skipped from the observation table.

Why this matters: missing values should not become fake categories or zeroes.

### Numeric Conversion

The script converts Excel numbers and numeric-looking text into `numeric_value`.

Why this matters: Power BI and SQL need true numeric fields for measures, ranking, and aggregation.

### Percentage Conversion

If the source context says percent, percentage, share, or rate, values stored as decimal shares are converted to a 0-100 scale in `standardized_value`.

Example:

- `0.25` becomes `25`
- `25` remains `25`

Why this matters: mixed percent scales are a very common analytics mistake.

### Long-Format Master Table

The output uses a long structure:

`country + year + indicator + attribute + value`

Why this matters: long format is better for messy multi-indicator public datasets because not every indicator has the same years, units, or columns.

### Dimension Tables

The script creates:

- `dim_country.csv`
- `dim_indicator.csv`

Why this matters: dimension tables make SQL and Power BI modeling cleaner and more professional.

### Validation

The validation report checks:

- Number of raw workbooks
- Number of sheets processed
- Number of rows extracted
- Numeric vs text observations
- Missing country codes
- Missing years
- Possible duplicate business keys

Why this matters: a dashboard is only credible if the pipeline proves the data is reasonable.

## 6. Expected Output

After running the script, expect:

```text
Dataset/processed/master_oecd_affordable_housing.csv
Dataset/processed/dim_country.csv
Dataset/processed/dim_indicator.csv
Dataset/processed/sheet_extraction_summary.csv
Dataset/processed/cleaning_validation_report.csv
```

The master file is the main dataset for Step 3 EDA.

## 7. Common Mistakes

- Treating empty cells as zero.
- Mixing 0-1 percentage shares with 0-100 percentages.
- Manually editing Excel files.
- Combining all files into a wide table too early.
- Ignoring source rows and source columns.
- Dropping policy text because it is not numeric.

## 8. Best Practices

- Keep raw files unchanged.
- Use functions instead of repeated code.
- Track source workbook, sheet, row, and column.
- Separate fact data from dimension data.
- Validate after cleaning.
- Keep the cleaning script rerunnable.

## 9. Resume Value

You can now say:

> Built a Python data-cleaning pipeline to extract, standardize, validate, and merge 27 OECD Affordable Housing Excel workbooks into a clean long-format analytical dataset with country and indicator dimension tables.

This is much stronger than saying:

> Made a Power BI dashboard.

## 10. What To Commit To GitHub

Commit:

- `Python/clean_oecd_affordable_housing.py`
- `docs/STEP_02_DATA_CLEANING.md`
- `Dataset/processed/master_oecd_affordable_housing.csv`
- `Dataset/processed/dim_country.csv`
- `Dataset/processed/dim_indicator.csv`
- `Dataset/processed/sheet_extraction_summary.csv`
- `Dataset/processed/cleaning_validation_report.csv`

Do not commit temporary files, caches, or manually edited Excel copies.
# Step 2 – Data Cleaning

## Objective

Convert the OECD publication-style Excel workbooks into clean, analysis-ready datasets for exploratory analysis, SQL, and Power BI.

The raw workbooks are not organized as analysis-ready tables. They contain chart sheets, appendix tables, merged cells, policy text, titles, notes, and different worksheet layouts that require preprocessing before analysis.

---

## Cleaning Overview

The cleaning pipeline performs the following tasks:

- Preserve the original source files
- Extract data from multiple Excel workbooks
- Standardize country names
- Clean numeric and percentage values
- Remove duplicate observations
- Generate dimension tables
- Validate the final dataset

The entire process is automated through a reusable Python script.

---

## Project Files

### Source

- `Python/clean_oecd_affordable_housing.py`

### Generated Outputs

- `Dataset/processed/master_oecd_affordable_housing.csv`
- `Dataset/processed/dim_country.csv`
- `Dataset/processed/dim_indicator.csv`
- `Dataset/processed/sheet_extraction_summary.csv`
- `Dataset/processed/cleaning_validation_report.csv`

---

## Running the Pipeline

From the project root:

```bash
python Python/clean_oecd_affordable_housing.py
```

If Python is not available, install Python 3.11 or later and install the required packages using:

```bash
pip install -r requirements.txt
```

---

## Cleaning Process

### Manifest Loading

The pipeline reads the workbook metadata stored in:

```text
Dataset/data_source_manifest.csv
```

The manifest provides a single source of metadata for all downloaded OECD workbooks.

---

### Workbook Processing

Each workbook listed in the manifest is processed automatically.

Automating this step keeps the workflow reproducible and avoids manual extraction from individual Excel files.

---

### Country Standardization

Country names are standardized using a controlled mapping.

Examples:

- UK → United Kingdom
- USA → United States
- Turkey / Türkiye → Turkiye
- Slovakia → Slovak Republic

Standardized names improve joins, filtering, and reporting consistency.

---

### Missing Values

Blank cells, `..`, `n/a`, and similar placeholders are treated as missing values and excluded from the observation table.

Missing values are preserved as missing rather than converted to zero.

---

### Numeric Conversion

Numeric-looking text and Excel numeric values are converted into a numeric field (`numeric_value`) suitable for analysis.

---

### Percentage Standardization

Where indicators represent percentages, decimal shares are converted to a consistent 0–100 scale.

Example:

- 0.25 → 25
- 25 → 25

This avoids inconsistencies when combining data from multiple workbooks.

---

### Master Dataset

The cleaned observations are stored in a long-format dataset using the structure:

```text
country + year + indicator + attribute + value
```

This format supports indicators with different reporting years, measurement units, and structures.

---

### Dimension Tables

The pipeline generates:

- `dim_country.csv`
- `dim_indicator.csv`

These tables simplify data modeling in SQL and Power BI.

---

### Data Validation

The validation report summarizes:

- Workbooks processed
- Sheets processed
- Rows extracted
- Numeric observations
- Text observations
- Missing country codes
- Missing years
- Duplicate business keys

Validation helps identify potential data quality issues before analysis.

---

## Output Files

Running the pipeline generates:

```text
Dataset/processed/master_oecd_affordable_housing.csv
Dataset/processed/dim_country.csv
Dataset/processed/dim_indicator.csv
Dataset/processed/sheet_extraction_summary.csv
Dataset/processed/cleaning_validation_report.csv
```

The master dataset is used for exploratory analysis, SQL, and Power BI.

---

## Common Data Quality Issues

During cleaning, the following issues are addressed:

- Missing values
- Inconsistent country names
- Mixed percentage formats
- Duplicate observations
- Publication metadata within worksheets
- Mixed worksheet layouts

---

## Best Practices

- Preserve raw source files.
- Keep the cleaning pipeline fully reproducible.
- Separate fact and dimension data.
- Track workbook, sheet, row, and column metadata.
- Validate outputs after each processing stage.
- Avoid manual edits to source files.

---

## Why This Step Matters

Cleaning and standardizing the source data creates a consistent analytical dataset that can be used reliably for exploratory analysis, SQL queries, KPI development, and Power BI reporting.