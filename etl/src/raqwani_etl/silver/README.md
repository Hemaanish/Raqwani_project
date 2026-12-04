# Metro Bronze-to-Silver loader

This package contains one MySQL Bronze-to-Silver pipeline per division. Each pipeline reads Bronze tables, applies its configured dictionary mappings and business checks, and writes typed Silver targets. It does not read CSV files. Logs, checkpoints, rejects, and errors are written to `silver_stagging`.

```text
silver/
├── metro.py
├── division_runner.py
├── <division_name>.py
├── <division_name>_transformation.py
└── divisions/
    └── metro_construction/
        └── entities.py

SQL DDL is maintained separately under `etl/sql/silver/` (SQL files only). Apply scripts in filename order before running a pipeline. The runtime verifies that the schemas, target columns, and primary keys already exist; it does not create or alter tables.
```

`divisions/metro_construction/entities.py` owns Metro's Silver load order, source-to-target naming, key overrides, technical columns, and dictionary supplementation. `metro.py` remains the runner and CLI implementation. When another division receives a Silver pipeline, add a peer folder under `silver/divisions/` for that division's entity metadata.

## Metro notebook transformations

`metro_notebook_transformations.py` applies the Metro rules from `Notebook Transformations.xlsx` on top of standard trimming and typed conversions:

- Collapse repeated whitespace and normalize workbook-listed measurement, material receiving, eight inspection type, inspection result, and IPC payment status values to canonical spellings. Unmapped non-empty statuses are preserved trimmed and logged as warnings.
- Keep the cleaned source `unit_of_measure` and derive `uom_code` plus optional `pack_size` for BOQ, material catalog, and site delivery notes. Unmapped UOM values remain intact in `unit_of_measure`; derived values are NULL and a warning is logged.
- Validate material catalog stock arithmetic: `quantity_available` must equal `quantity_on_hand - quantity_allocated`. Violations are rejected and written to the Silver reject log.
- Store material catalog stock quantity fields as `INT`; current profiled Bronze values are whole numbers. Future non-integral values will fail conversion and be rejected.
- Copy Bronze `_source_file_name`, `_source_system`, `_division_name`, `_load_id`, and `_ingested_at` into nullable Silver lineage columns on Metro outputs. Shared client/site targets have nullable lineage fields so other divisions remain compatible; Metro populates them from its shared Bronze sources. Silver `ingested_at` remains the Silver processing time.

These changes are introduced by `sql/silver/51_metro_notebook_transformations.sql`. The DDL helper skips already-present `ADD COLUMN` operations, so it can be rerun. The transformation version is bumped so resuming a batch created under earlier Metro rules restarts affected entities from the beginning.

The extended Metro rules are in `metro_notebook_transformations.py` and the `52_metro_derived_columns_and_rules.sql` migration. They add boolean and numeric normalization, VAT/CR checks, GPS coordinates, person designation/name fields, derived payroll, margin, reorder, contract, progress, delivery, inspection, and IPC columns. Material quantities remain decimal to retain fractional quantities. Progress and delivery duplicates use latest `ingested_at` then `_load_id`; older duplicate rows remain auditable in the reject log as `DUPLICATE_SUPERSEDED`. `needs_reorder` means available quantity is at or below the reorder level. `is_mill_cert_verified` currently means a certificate reference is present; this pipeline does not verify a certificate against an external registry. Reference IDs remain ordinary columns and no FK existence checks run. Use `python .\\scripts\\apply_silver_ddl.py --metro-only` to apply shared prerequisites and Metro SQL while skipping other division DDL.

For `metro_skilled_manpower_master_silver`, Bronze `full_name` is split into `designation` (for example `Eng.` → `Engineer`) and the cleaned, title-cased person name in `full_name`. These columns are adjacent; `annual_payroll_sar` is immediately after `monthly_payroll_sar`. The migration backfills `full_name` from the prior `clean_name` column and removes that redundant column.

Migration `55_metro_metadata_column_order.sql` places lineage and technical metadata at the end of each of the 12 Metro Silver target tables, after all business and derived columns.

## Naming and table mapping

Division-owned entities map `<division>_<entity>_bronze` to `<division>_<entity>_silver`. All divisions share `client_master_bronze` → `client_master_silver` and `project_site_master_bronze` → `project_site_master_silver`.

| Bronze source | Silver target | Key used by loader |
|---|---|---|
| `client_master_bronze` | `client_master_silver` | `client_id` |
| `project_site_master_bronze` | `project_site_master_silver` | `project_site_id` |
| `metro_trade_discipline_master_bronze` | `metro_trade_discipline_master_silver` | `trade_code` |
| `metro_boq_bill_of_quantities_master_bronze` | `metro_boq_bill_of_quantities_master_silver` | `boq_code` |
| `metro_construction_material_catalog_bronze` | `metro_construction_material_catalog_silver` | `material_id` |
| `metro_skilled_manpower_master_bronze` | `metro_skilled_manpower_master_silver` | `manpower_id` |
| `metro_construction_project_master_bronze` | `metro_construction_project_master_silver` | `project_id` (candidate; dictionary does not mark it PK) |
| `metro_prime_contract_header_bronze` | `metro_prime_contract_header_silver` | `contract_id` (candidate; dictionary marks it as an FK) |
| `metro_progress_measurement_lines_bronze` | `metro_progress_measurement_lines_silver` | `progress_line_id` |
| `metro_material_site_delivery_note_bronze` | `metro_material_site_delivery_note_silver` | `delivery_note_id` |
| `metro_site_inspection_request_qa_log_bronze` | `metro_site_inspection_request_qa_log_silver` | `inspection_request_id` |
| `metro_interim_payment_certificate_invoice_bronze` | `metro_interim_payment_certificate_invoice_silver` | `ipc_invoice_id` (candidate; dictionary does not mark it PK) |

Keys omitted or mislabeled in the data dictionary are explicit loader configuration. Each Silver table has only its configured primary key and no foreign-key constraints. The pipeline does not require referenced client, site, project, contract, or product rows to exist. Identical duplicate business-key extras are counted and rejected; all rows in a conflicting duplicate-key group are counted and rejected. Key columns are sized to stay within MySQL's `utf8mb4` index limit, and values are never silently truncated.

## Transformations and validation

- Trim strings; convert empty strings to `NULL`; preserve identifiers as strings, including leading zeroes.
- Convert dictionary `DATE`, `DECIMAL`, `INT`, and `BOOLEAN` fields to typed MySQL values. Metro date standardization accepts ISO dates, midnight ISO timestamps, named-month dates, and the profiled numeric conventions: slash dates are `DD/MM/YYYY`; hyphen dates are `MM-DD-YYYY`. Numeric values are converted to MySQL `DATE`. Invalid calendar dates and non-midnight timestamps in `DATE` fields are rejected. Ambiguous comma-only decimal values are also rejected.
- Reject required nulls, malformed values, missing business keys, negative delivery/progress quantities, invalid progress percentages, and contracts whose start date is after end date.
- Retain reference-like identifiers as ordinary business columns; no foreign-key lookup or referential validation is performed.
- Emit warnings for progress earned-value and Metro IPC arithmetic differences. The loader does not impose a universal retention percentage, VAT rate, or concrete transit threshold.
- Compute SHA-256 over ordered normalized business fields. New keys insert, changed hashes update, and identical hashes do not change `updated_at`.
- Keep first-load metrics distinct: `rows_unchanged` counts keys already present before the run. Duplicate source records are counted in `source_duplicate_rows` and `rows_rejected`, then recorded in `etl_silver_reject_log` with `DUPLICATE_EXACT` or `DUPLICATE_CONFLICT`.

## Control data

All Silver control tables are in the requested `silver_stagging` schema (configurable by `SILVER_STAGING_DB_NAME`):

- `etl_silver_batch_log`
- `etl_silver_entity_log`
- `etl_silver_reject_log`
- `etl_silver_error_log`
- `etl_silver_load_state`

The runner snapshots each Bronze table row count and uses a deterministic sort plus committed offset for chunk resumability. Resume is refused if the source row count differs from the saved snapshot. Since the Bronze loader is append-only, rerunning a full scan is also idempotent. Run the loader only after confirming candidate keys are valid for the deployed Bronze data.

## Metro incremental loading

Metro supports `--incremental`, using each Bronze table's `(_ingested_at, _load_id)` pair as its watermark. A full scan records the watermark for later runs. If no successful baseline watermark exists yet, the first incremental run processes the available source snapshot and establishes one. Each incremental run captures a fixed upper watermark, limits duplicate preflight and ordered pagination to that same window, and advances the successful watermark only after the entity finishes. `--resume` restores the saved load mode, watermark bounds, and committed offset for a failed incremental entity. Incremental processing stops if any Bronze row has a NULL `_ingested_at` or `_load_id`.

This design assumes Bronze is append-only. Changes to a Bronze row already behind the successful watermark are not detected by incremental mode; run a full scan to reconcile historical edits. Before using the updated Metro runner, apply the additive state-table migration from the ETL project root with `python .\\scripts\\apply_silver_ddl.py --metro-only`.

## Industrial Trading transformations

`industrial_trading_transformation.py` applies the Trading cleanup and row checks from the supplied specification. It trims and collapses whitespace, parses SAR amounts with `Decimal`, standardizes active flags and statuses, expands scientific notation in VAT IDs while flagging source values that may have lost Excel precision, parses the stock-count date, splits GPS coordinates, and adds the canonical product `uom_code`. It validates row-level stock balances, quantity bounds, sales/purchase arithmetic, VAT totals, date order, identifiers, and selected master data formats. Unknown unit/status formats and some operational conventions are warnings so they can be reviewed without discarding valid transactions. Cross-table totals and reference lookups are not enforced because the agreed Silver model has no foreign-key checks.

Trading follows the supplied specification by storing counted quantities as `INT` and prices/amounts in the stated decimal precision. Non-integral quantity strings fail conversion rather than being silently rounded. Configured business and person names are title-cased; identifiers remain strings. Cross-table totals and referential lookups are not row-level checks in this implementation. Apply the Trading SQL migration and shared prerequisites with `python .\\scripts\\apply_silver_ddl.py --trading-only` from the ETL project root, then run `python -m raqwani_etl.silver.industrial_trading` (or add `--dry-run` first).

Trading warehouse managers are split into `warehouse_manager_designation` and `warehouse_manager_name`; the raw Silver `warehouse_manager` column is removed. The shared site manager is stored as `project_lead_manager_designation` and `project_lead_manager_name`, replacing both the raw `project_lead_manager` and legacy `project_lead_manager_clean_name` fields. The shared site transformation is also supported by the Metro loader.
