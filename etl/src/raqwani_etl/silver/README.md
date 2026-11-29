# Metro Bronze-to-Silver loader

This package contains the Metro-only Silver implementation. It reads MySQL Bronze tables and writes typed Silver tables; it does not read CSV files. Shared Silver processing lives directly under `silver/`; Metro-specific entity configuration lives under `silver/divisions/metro_construction/`, following the Bronze division organization.

```text
silver/
├── metro.py
├── divisions/
│   └── metro_construction/
│       ├── __init__.py
│       └── entities.py
└── README.md
```

`divisions/metro_construction/entities.py` owns Metro's Silver load order, source-to-target naming, key overrides, technical columns, and dictionary supplementation. `metro.py` remains the runner and CLI implementation. When another division receives a Silver pipeline, add a peer folder under `silver/divisions/` for that division's entity metadata.

## Naming and table mapping

For Metro-owned entities, the source is `<existing Bronze table>` and the Silver target uses the `metro_` prefix plus `_silver`. The shared source tables `client_master_bronze` and `project_site_master_bronze` are intentionally mapped to `metro_client_master_silver` and `metro_project_site_master_silver` to keep this first implementation scoped to Metro.

| Bronze source | Silver target | Key used by loader |
|---|---|---|
| `client_master_bronze` | `metro_client_master_silver` | `client_id` |
| `project_site_master_bronze` | `metro_project_site_master_silver` | `project_site_id` |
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

The candidate keys omitted from the dictionary are explicit loader configuration, not verified constraints in Bronze. The loader checks for null and conflicting duplicates before loading. Identical duplicate business rows are counted and upserted idempotently; conflicting values for the same candidate key stop that entity and are recorded as an entity error for source resolution. The shared supplemental dictionary declares identifiers as `VARCHAR(1024)`, which is too wide for a full `utf8mb4` primary-key index. Silver caps these key columns at `VARCHAR(255)` and rejects any longer key value rather than truncating it. Current Bronze maximum key lengths were profiled before applying this mapping.

## Transformations and validation

- Trim strings; convert empty strings to `NULL`; preserve identifiers as strings, including leading zeroes.
- Convert dictionary `DATE`, `DECIMAL`, `INT`, and `BOOLEAN` fields to typed MySQL values. Metro date standardization accepts ISO dates, midnight ISO timestamps, named-month dates, and the profiled numeric conventions: slash dates are `DD/MM/YYYY`; hyphen dates are `MM-DD-YYYY`. Numeric values are converted to MySQL `DATE`. Invalid calendar dates and non-midnight timestamps in `DATE` fields are rejected. Ambiguous comma-only decimal values are also rejected.
- Reject required nulls, malformed values, missing business keys, negative delivery/progress quantities, invalid progress percentages, and contracts whose start date is after end date.
- Check dictionary-declared foreign keys against already loaded Silver parent tables. Orphan rows are rejected with rule IDs and raw Bronze row lineage.
- Emit warnings for progress earned-value and Metro IPC arithmetic differences. The loader does not impose a universal retention percentage, VAT rate, or concrete transit threshold.
- Compute SHA-256 over ordered normalized business fields. New keys insert, changed hashes update, and identical hashes do not change `updated_at`.
- Keep first-load metrics distinct: `rows_unchanged` counts keys already present before the run. Additional identical-key rows are counted in `source_duplicate_rows` and `rows_rejected`, then recorded in `etl_silver_reject_log` with rule `DUPLICATE_EXACT`; every row in a conflicting duplicate-key group is rejected with `DUPLICATE_CONFLICT`.

## Control data

All Silver control tables are in the requested `silver_stagging` schema (configurable by `SILVER_STAGING_DB_NAME`):

- `etl_silver_batch_log`
- `etl_silver_entity_log`
- `etl_silver_reject_log`
- `etl_silver_error_log`
- `etl_silver_load_state`

The runner snapshots each Bronze table row count and uses a deterministic sort plus committed offset for chunk resumability. Resume is refused if the source row count differs from the saved snapshot. Since the Bronze loader is append-only, rerunning a full scan is also idempotent. Run the loader only after confirming candidate keys are valid for the deployed Bronze data.
