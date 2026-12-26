# IPL Cricket Analytics — Snowflake Data Engineering Project

An end-to-end IPL cricket analytics data engineering project built using Python, Snowflake SQL, and Cricsheet ball-by-ball data. The project ingests match datasets, validates data quality, loads raw data into Snowflake, builds analytical fact tables, and supports cricket-related business analysis.

## Project Overview

This project demonstrates a data engineering workflow covering:

- Dataset ingestion and extraction
- Data quality validation
- Snowflake data warehouse loading
- SQL-based transformation and analytics
- Business analysis using match, player, team, and venue data
- Pipeline orchestration
- Snowflake execution audit logging
- Unit testing

## Architecture

```text
Cricsheet IPL Dataset
        |
        v
Python Dataset Download
        |
        v
Dataset Extraction
        |
        v
Dataset Validation
        |
        v
Snowflake RAW Schema
        |
        v
TRANSFORM Schema
        |
        v
ANALYTICS Schema
        |
        v
Business Analysis
        |
        v
Cricket Analytics Insights
```

Pipeline execution auditing is handled separately through the Snowflake `AUDIT` schema.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Dataset ingestion, validation, and orchestration |
| Snowflake | Cloud data warehouse |
| Snowflake SQL | Transformations and analytics |
| Pandas | Dataset processing |
| Cricsheet | IPL match and ball-by-ball data source |
| Pytest | Unit testing |
| Git | Version control |

## Dataset

The project uses IPL match data from Cricsheet.

Dataset website: https://cricsheet.org/

### Validated Dataset Statistics

| Metric | Count |
|---|---:|
| Match metadata files | 1,243 |
| Valid matches | 1,243 |
| Ball-by-ball files | 1,243 |
| Valid ball-by-ball files | 1,243 |
| Invalid match metadata | 0 |
| Invalid ball files | 0 |
| Raw ball-by-ball records loaded into Snowflake | 295,732 |

Dataset counts reflect the current project dataset and validation run.

## Snowflake Data Warehouse

Database:

`IPL_ANALYTICS_DB`

Schemas:

| Schema | Purpose |
|---|---|
| `RAW` | Stores ingested source match and ball-by-ball data |
| `TRANSFORM` | Stores staging and transformed data |
| `ANALYTICS` | Stores analytical fact tables and derived metrics |
| `AUDIT` | Stores pipeline execution logs |

### Analytics Fact Tables

| Table | Description |
|---|---|
| `FACT_MATCH_SUMMARY` | Match-level summary metrics |
| `FACT_SUPER_OVER_SUMMARY` | Super-over match summaries |
| `FACT_BATTING_SUMMARY` | Player batting metrics |
| `FACT_BOWLING_SUMMARY` | Player bowling metrics |

### Business Analysis

The project includes SQL analyses for:

- Team performance
- Player performance
- Venue performance
- Toss impact
- Innings analysis
- Run chase analysis
- Dismissal analysis
- Extras analysis
- Season trends
- Head-to-head team analysis
- Player season consistency
- Player season performance rankings
- Team season batting and bowling metrics
- Seasonal toss impact

## Project Structure

```text
ipl-cricket-analytics/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── ...
│
├── docs/
├── notebooks/
│
├── src/
│   ├── ingestion/
│   │   ├── download_dataset.py
│   │   ├── extract_dataset.py
│   │   ├── parse_match_info.py
│   │   ├── validate_dataset.py
│   │   └── load_to_snowflake.py
│   │
│   └── pipeline/
│       ├── run_pipeline.py
│       └── snowflake_audit.py
│
├── sql/
│   ├── 02_raw/
│   ├── 03_transform/
│   ├── 05_analytics/
│   ├── 06_business_analysis/
│   └── 07_audit/
│
├── tests/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/velabisekh/ipl-cricket-analytics.git
cd ipl-cricket-analytics
```

### 2. Create a Python virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
python -m pip install pytest
```

### 4. Configure environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

Configure the required Snowflake connection variables in `.env` using your own Snowflake credentials.

**Never commit `.env` or expose Snowflake credentials publicly.**

## Running the Pipeline

### Preview pipeline execution

```bash
python -m src.pipeline.run_pipeline --dry-run
```

### Run dataset validation only

```bash
python -m src.pipeline.run_pipeline --validate-only
```

### Run validation with Snowflake audit logging

```bash
python -m src.pipeline.run_pipeline --validate-only --enable-audit
```

### Run pipeline without Snowflake raw loading

```bash
python -m src.pipeline.run_pipeline --skip-load
```

### Enable Snowflake raw loading explicitly

```bash
python -m src.pipeline.run_pipeline --load-to-snowflake
```

> Important: The raw loader currently expects the target raw tables to be empty. Avoid rerunning raw loading against already populated tables without first reviewing the loader's behavior and target data.

## SQL Execution

SQL scripts are organized by processing layer:

1. `sql/02_raw/` — Create raw tables
2. `sql/03_transform/` — Create and load staging tables
3. `sql/05_analytics/` — Create and load analytics fact tables and execute analytical queries
4. `sql/06_business_analysis/` — Execute business analysis queries
5. `sql/07_audit/` — Create the pipeline audit table

Execute scripts in the appropriate dependency order in Snowflake.

## Pipeline Audit Logging

The pipeline supports Snowflake audit logging through:

`IPL_ANALYTICS_DB.AUDIT.PIPELINE_EXECUTION_LOG`

Each audited pipeline step records:

- Pipeline run ID
- Step name
- Execution status
- Start timestamp
- End timestamp
- Execution duration
- Error message, when applicable

Supported statuses:

- `STARTED`
- `SUCCESS`
- `FAILED`

Audit logging is enabled using:

```bash
python -m src.pipeline.run_pipeline --validate-only --enable-audit
```

## Testing

Run the complete test suite:

```bash
python -m pytest -v
```

### Current Test Results

| Test Category | Tests |
|---|---:|
| Pipeline orchestration | 4 |
| Snowflake audit handling | 6 |
| Dataset validation | 8 |
| **Total** | **18** |

All 18 tests passed in the latest test run.

## Key Outcomes

- Validated 1,243 IPL match metadata files.
- Validated 1,243 ball-by-ball files.
- Loaded 295,732 ball-by-ball records into Snowflake RAW tables.
- Built four analytical fact tables.
- Developed SQL-based team, player, venue, toss, and season analysis.
- Implemented Snowflake pipeline audit logging.
- Verified audit execution end-to-end.
- Implemented unit tests for pipeline execution, audit handling, and data validation.

## Future Enhancements

- Build an interactive IPL analytics dashboard.
- Add automated scheduled pipeline execution.
- Improve incremental data loading.
- Add more advanced player and team performance metrics.
- Integrate automated data quality monitoring.

## Author

**Velabisekh K**

GitHub: https://github.com/velabisekh

