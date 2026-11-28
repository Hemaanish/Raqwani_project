# Raqwani Division Bronze Ingestion

This package appends configured division CSV entities from `Raqwani data/` to matching `*_bronze` tables in the MySQL `bronze` database. It supports:
- **Metro Construction and Maintenance** (`metro-construction-etl`, 12 configured entities)
- **Ecotech Shutdown and Industrial Services** (`ecotech-etl`, 13 configured entities)
- **Heavy Equipment Rental** (`heavy-equipment-rental-etl`, 13 rental entities)
- **Healthcare and Medical Supplies** (`healthcare-medical-supplies-etl`, 12 configured entities)
- **Industrial Trading** (`trading-etl`, 13 operational entities)
- **Piping and Fabrication** (`piping-fabrication-etl`, 13 operational entities)

It uses each division's data dictionary (plus Ecotech ER-diagram supplemental schema mappings) for business column names and nullability, stores business values as `VARCHAR` so dates and formatted amounts retain their source text, and adds five lineage columns: `_source_file_name`, `_source_system`, `_division_name`, `_load_id`, and `_ingested_at`. Business keys are not declared as database constraints, so repeated source rows are retained. The audit/control tables are stored separately in `bronze_stagging` by default (`AUDIT_DB_NAME` in `.env`).

## Setup

Install [uv](https://docs.astral.sh/uv/), then from this directory run:

```powershell
uv venv .venv
.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
uv sync --extra dev
```

Edit `.env` with the local MySQL credentials. `DB_NAME` should be `bronze`; `AUDIT_DB_NAME` defaults to `bronze_stagging`. The defaults expect this project directory to be inside the extracted data folder. Override `SOURCE_ROOT` and `PROCESSED_ROOT` if your layout differs.


## Initialize and run

```powershell
uv run python scripts/init_database.py
uv run metro-construction-etl
# Or for Ecotech Shutdown & Industrial Services:
uv run ecotech-etl
# Or for Heavy Equipment Rental:
uv run heavy-equipment-rental-etl
# Or for Healthcare and Medical Supplies:
uv run healthcare-medical-supplies-etl
# Or for Industrial Trading:
uv run trading-etl
# Or for Piping and Fabrication:
uv run piping-fabrication-etl
```

Initialization creates the databases if needed and installs the shared audit tables. The runner creates each Bronze table from its division data dictionary on first use. Every transaction commits a 5,000-row batch together with its batch log and checkpoint. A failed batch rolls back, gets a failure record in a separate transaction, and stops that file. A rerun resumes after the last committed source row. On full load success, the source is moved into that division's `processed_data/<source-folder>/` directory. If a filename already exists there, the new archive gets a UTC timestamp suffix. A failed archival retains the successful checkpoint and reports `archive_failed`; rerunning retries archival without inserting those rows again. Shared filenames in different source folders use division-specific checkpoint identities.

Audit tables are `etl_batch_logs`, `etl_control_log`, `etl_load_detail`, and `etl_load_state` in `bronze_stagging`. `etl_batch_logs` summarizes each pipeline run; every file attempt gets a new `load_id` in `etl_load_detail` and shares the run's `batch_id`. The detail row records its last successful batch and failed batch, if any. `etl_load_state` stores the latest committed batch and source row per file, so a rerun resumes at the next uncommitted batch. `etl_control_log` records validation and batch outcomes linked to both IDs. Rows are loaded as-is, so there is no rejected-row count. Initialization creates the tables and upgrades the previous audit schema in place. A text log is written to the division-specific filename under `logs/`.

## Failure email alerts

Schema mismatches, failed batches, archive failures, and failed pipeline runs are written to the division log and audit tables. To also send an email, configure `ALERT_EMAIL_ENABLED=true` plus `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`, and `ALERT_EMAIL_TO` in `.env`. Multiple recipients may be separated with commas. Email delivery failures are logged and do not hide the original ETL failure.

## Scope

This is raw Bronze ingestion only. It does not create Silver/Gold models, cleanse values, enforce business keys, reject duplicates, or apply checksum based skipping. Business column names follow each division's data dictionary, with explicit supplemental schemas for operational CSVs absent from a dictionary and columns present in source headers but missing from a dictionary. Bronze storage types are `VARCHAR` to preserve source text. The Enterprise Data Dictionary folder is reference material and is not extracted into Bronze.

## Metro Bronze-to-Silver ETL

The separate Metro Silver loader reads only the Metro-related tables from MySQL `bronze`; it does not read CSV data or change the Bronze loader. It creates typed target tables in MySQL `silver`. All Silver operational logs, entity logs, rejects, errors, and load checkpoints are created in the explicitly requested `silver_stagging` schema. This spelling is intentional and distinct from the existing Bronze audit schema.

Configure the connection using `DB_HOST`, `DB_PORT`, `DB_USER`, and `DB_PASSWORD`. The database defaults are `BRONZE_DB_NAME=bronze`, `SILVER_DB_NAME=silver`, and `SILVER_STAGING_DB_NAME=silver_stagging`; these may be set in the environment without changing the Bronze ETL's `DB_NAME` or `AUDIT_DB_NAME` settings. The configured MySQL user needs read access to Bronze and create/write access to Silver and `silver_stagging`.

From the `etl/` directory, install the updated package and run:

```powershell
uv sync
uv run metro-bronze-to-silver
```

Useful options:

```powershell
uv run metro-bronze-to-silver --dry-run
uv run metro-bronze-to-silver --entity metro_progress_measurement_lines
uv run metro-bronze-to-silver --resume
uv run metro-bronze-to-silver --chunk-size 2000
```

The runner uses the Metro data dictionary plus supplemental schemas for shared client/site tables. It verifies source columns and candidate business keys, applies typed conversion and Metro validation, checks declared foreign-key references against already loaded Silver parents, and upserts by the selected key. Rows failing validation are written to `silver_stagging.etl_silver_reject_log`; unexpected failures go to `etl_silver_error_log`. Key candidates for entities without a declared primary key are explicit in the Metro runner and should be confirmed against actual data before production loads. For exact duplicate business keys, the first deterministic row can load and additional rows are counted and rejected. If rows with the same key have conflicting normalized values, all rows in that key group are rejected for review.
