# Data Pipeline Test Suite

A comprehensive test suite to validate data consistency between MySQL and Google BigQuery for the data pipeline.

## Overview

This test suite validates that data copied from MySQL to Google BigQuery is **exactly identical** with zero tolerance for differences. The suite checks:
- Row counts match exactly between databases (data up to yesterday, excluding today)
- Schema structures are consistent
- Sample data values are identical (data up to yesterday, excluding today)
- Aggregate metrics match exactly within time periods (last 30 days, last 7 days, 2 days ago)

**Important**: All tests exclude today's data since it may still be syncing. Tests validate data up to yesterday.

## Tables Tested

- `daily_purchase_report`
- `acquirer_account_fee_rules`
- `spell_purchase_success_rate`

**Note**: BigQuery tables have two key differences from MySQL:
1. Two additional pipeline columns (`_dlt_load_id` and `_dlt_id`) are added by the data pipeline tool
2. Column names are converted from camelCase to snake_case (e.g., `createdOnDate` → `created_on_date`)

The test suite automatically handles both differences.

## Installation

### Prerequisites

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) package manager
- Access to MySQL database
- Google Cloud service account with BigQuery access

### Setup

1. Install dependencies:
```bash
uv sync
```

2. Create a `.env` file from the template:
```bash
cp .env.example .env
```

3. Configure your `.env` file with your credentials:
```bash
# MySQL Configuration
MYSQL_HOST=your-mysql-host
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_database

# Google BigQuery Configuration
GCP_PROJECT_ID=your-project-id
GCP_DATASET_ID=your_dataset_id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json

# Test Configuration
SAMPLE_SIZE=100
```

## Running Tests

### Run All Tests
```bash
uv run pytest
```

### Run Specific Test Categories

Run only row count tests:
```bash
uv run pytest -m row_count
```

Run only schema validation tests:
```bash
uv run pytest -m schema
```

Run only sample data tests:
```bash
uv run pytest -m sample
```

Run only aggregate comparison tests:
```bash
uv run pytest -m aggregate
```

Run only numeric aggregate tests:
```bash
uv run pytest tests/test_numeric_aggregates.py -v
```

### Run Tests for Specific Table

```bash
uv run pytest -k "daily_purchase_report"
```

### Run Tests in Parallel

```bash
uv run pytest -n auto
```

### Verbose Output

```bash
uv run pytest -v
```

## Test Categories

### 1. Row Count Validation
- Validates that the total number of rows in each table matches **exactly** between MySQL and BigQuery
- Zero tolerance - any difference will fail the test
- Only checks data up to yesterday (excludes today's data which may still be syncing)

### 2. Schema Validation
- Compares column names between databases (handles camelCase → snake_case conversion)
- Validates data type mappings (MySQL → BigQuery)
- Checks for missing or extra columns
- Allows expected pipeline columns (`_dlt_load_id` and `_dlt_id`) added by the data pipeline tool
- Verifies BigQuery has exactly 2 more columns than MySQL (the pipeline columns)
- Automatically converts MySQL column names to snake_case before comparison

### 3. Sample Data Checks
- Compares random samples of actual data (up to yesterday)
- Validates that values match for the same primary keys
- Checks NULL value consistency
- Reports match rate and specific mismatches
- Excludes today's data to avoid testing incomplete syncs
- Automatically excludes pipeline columns (`_dlt_load_id`, `_dlt_id`) from data comparison
- Handles column name conversion (MySQL camelCase → BigQuery snake_case)

### 4. Aggregate Comparisons
- Compares row counts within specific time periods:
  - Last 30 days (ending yesterday)
  - Last 7 days (ending yesterday)
  - 2 days ago (single day check)
- Validates min/max date ranges match
- All date ranges end at yesterday to exclude today's potentially incomplete data

### 5. Numeric Aggregate Validation
- Validates SUM, AVG, and COUNT aggregations grouped by date
- Tests numeric columns like:
  - Transaction counts and amounts
  - Fee percentages and fixed amounts
  - Success/failure rates
- Compares aggregated values between MySQL and BigQuery for each date
- Allows small floating-point differences (0.01) for decimal comparisons
- Validates data consistency across grouped calculations

## Configuration Options

Edit `.env` to customize:

- `SAMPLE_SIZE`: Number of random rows to compare (default: 100)

## Test Structure

```
tests/
├── __init__.py
├── conftest.py                 # Pytest fixtures and configuration
├── test_row_counts.py          # Row count validation tests
├── test_schema.py              # Schema validation tests
├── test_sample_data.py         # Sample data comparison tests
├── test_aggregates.py          # Aggregate comparison tests
├── test_numeric_aggregates.py  # Numeric aggregations grouped by date
└── utils/
    ├── __init__.py
    ├── db_connections.py       # Database connection utilities
    └── validators.py           # Data validation logic
```

## Interpreting Results

### Successful Test
```
tests/test_row_counts.py::TestRowCounts::test_row_count_matches[daily_purchase_report] PASSED
```

### Failed Test Example
```
tests/test_row_counts.py::TestRowCounts::test_row_count_matches[daily_purchase_report] FAILED
AssertionError: Row count mismatch for daily_purchase_report:
MySQL=1000000, BigQuery=999999, Difference=1 (0.00%)
```

Note: Even a single row difference will cause the test to fail.

## Troubleshooting

### Connection Issues

If you encounter connection errors:
1. Verify your MySQL credentials in `.env`
2. Check that your service account key path is correct
3. Ensure your service account has BigQuery Data Viewer permissions

### Type Mismatch Errors

The test suite includes MySQL → BigQuery type mapping. If you see type mismatches:
- Review the mapping in `tests/utils/validators.py:DataValidator.map_mysql_type_to_bq()`
- Custom types may need to be added to the mapping

**Key type mappings:**
- MySQL `DATETIME` → BigQuery `TIMESTAMP`
- MySQL `INT/BIGINT` → BigQuery `INTEGER`
- MySQL `VARCHAR/TEXT` → BigQuery `STRING`
- MySQL `DECIMAL` → BigQuery `NUMERIC`

### Pipeline Transformations

BigQuery tables differ from MySQL in two ways:

**1. Pipeline Columns**
- `_dlt_load_id`: Load identifier added by the data pipeline
- `_dlt_id`: Unique row identifier added by the data pipeline

These columns are automatically:
- Excluded from data value comparisons
- Allowed (not flagged as errors) in schema validation
- Counted in the expected column count (BigQuery should have MySQL columns + 2)

**2. Column Name Conversion**
The data pipeline converts column names from camelCase to snake_case:
- `createdOnDate` → `created_on_date`
- `terminalId` → `terminal_id`
- `paymentMethod` → `payment_method`

The test suite automatically handles this conversion when comparing schemas and data.

### Sample Size Too Large

If sample tests are slow, reduce `SAMPLE_SIZE` in `.env`:
```bash
SAMPLE_SIZE=50
```

## CI/CD Integration

Add to your CI pipeline:

```yaml
- name: Run Data Validation Tests
  run: |
    uv sync
    uv run pytest -v --tb=short
```

## Contributing

To add new tables to the test suite:

1. Add table name to the `tables` list in `tests/conftest.py`
2. Add date column mapping to `table_date_columns` fixture if applicable
3. Tests will automatically run for the new table
