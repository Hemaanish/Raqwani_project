# Raqwani MySQL Bronze-to-Silver Plan — Division-wise

## 1. Goal and boundaries

Build a separate Silver ETL that reads existing MySQL `bronze` tables, types and validates their text business values, applies approved transformations, and upserts accepted records to MySQL `silver` tables.

- **Source:** MySQL `bronze` tables only. Silver ETL must not read CSV files.
- **Destination:** MySQL `silver` tables.
- **Silver control/reject schema:** `silver_staging` (proposed).
- **Existing Bronze process:** CSV-to-Bronze ETL remains unchanged. It owns `bronze_stagging` and its checkpoints.

The repository currently has no Silver runner or Silver DDL. Bronze tables preserve source text and carry `_source_file_name`, `_source_system`, `_division_name`, `_load_id`, `_ingested_at`. Current division configurations cover 77 CSV entities (12/13 each), while the attached Silver proposal lists 65. Confirm actual live Bronze tables and reconcile names before implementation. The division dictionaries and ER diagrams are the basis for candidate rules below; candidates still need profiling and owner approval.

## 2. Database topology

```text
MySQL bronze (read-only) ──> Silver ETL ──> MySQL silver
                                      └──> MySQL silver_staging
                                           checkpoints / rejects / run logs
```

Configure `BRONZE_DB_NAME`, `SILVER_DB_NAME`, and `SILVER_AUDIT_DB_NAME` separately. Use read-only Bronze credentials and least-privilege Silver/control credentials. Prefer schemas on one MySQL server for simple transactions; if separate servers are required, design replay/reconciliation because Silver target writes and control checkpoints cannot share one local transaction.

## 3. Naming conventions — mandatory contract

### 3.1 Schemas and objects

| Object | Convention | Example |
|---|---|---|
| Bronze schema | `bronze` | `bronze` |
| Bronze table | `<division_prefix>_<entity>_bronze` | `rental_daily_equipment_timesheet_bronze` |
| Silver schema | `silver` | `silver` |
| Silver table | `<division_prefix>_<entity>_silver` | `rental_daily_equipment_timesheet_silver` |
| Silver control schema | `silver_staging` | `silver_staging` |
| Silver control tables | `etl_silver_<purpose>` | `etl_silver_entity_state` |
| Optional buffer | `stg_<division_prefix>_<entity>` | `stg_rental_daily_equipment_timesheet` |

Use the same division/entity stem from the *actual Bronze table* and change only the suffix `_bronze` to `_silver`. Never derive a target from guessed document naming if the live Bronze name differs. Keep division prefixes lowercase `snake_case`. Do not abbreviate an entity differently between layers. Do not create persistent per-entity buffers unless a measured need exists; bounded in-memory chunks are the default.

### 3.2 Columns and constraints

- Preserve business column names from the authoritative source dictionary unless a documented Silver rename is approved.
- Keep Bronze lineage columns in Silver when useful: `_source_file_name`, `_source_system`, `_division_name`, `_load_id`, `_ingested_at` (Bronze timestamp).
- Add exactly these Silver technical fields consistently: `ingested_at DATETIME(6)`, `updated_at DATETIME(6)`, `source_table VARCHAR(128)`, `row_hash CHAR(64)`.
- `ingested_at` is the first successful insertion time into Silver and never changes on upsert. `updated_at` changes only when a business attribute changes. `source_table` is the Bronze table. `row_hash` hashes canonical business fields and excludes audit/volatile lineage fields.
- Use a verified business key as a primary/unique key. Use composite keys only when profiling and owner review confirm the grain. Candidate dictionary key labels are not enough if contradictory or incomplete.
- Use `DECIMAL` for money/quantities, proper date/time types for validated dates, integer types for counts, and bounded `VARCHAR` for codes/labels. Use InnoDB and `utf8mb4`.
- SQL identifiers must be validated/quoted. Values must use parameterized SQL.

### 3.3 Control table names

Create these in `silver_staging`:

| Name | Purpose |
|---|---|
| `etl_silver_batch` | One record per Silver run, scope, status, and aggregate counts. |
| `etl_silver_entity_state` | Per-entity status, transformation version, last committed cursor and counts. |
| `etl_silver_reject` | Row/rule rejection reason, source lineage, and raw source JSON. |
| `etl_silver_error` | Infrastructure/SQL failures and tracebacks. |

Do not reuse or modify `bronze_stagging.etl_load_state`; it tracks CSV-to-Bronze ingestion, not Bronze-to-Silver.

## 4. Common transformations and validations

Apply these rules to each division; entity-specific rules follow below.

1. **Schema check:** Compare source columns to the versioned mapping manifest. Stop an entity on missing required columns or unexpected incompatible schema changes.
2. **Lineage capture:** Preserve Bronze source table and available `_source_*`, `_division_name`, `_load_id`, `_ingested_at` metadata.
3. **String cleanup:** Trim leading/trailing whitespace. Convert empty strings to `NULL` only for fields whose contract permits null. Preserve meaningful leading zeros in IDs and codes.
4. **Type conversion:** Parse dates using explicit accepted formats; parse decimals using explicit decimal/thousands separators; parse booleans and enumerated values through explicit maps. Do not silently convert invalid values to zero, current date, or a guessed status.
5. **Key checks:** Reject missing keys. Profile uniqueness and confirm key grain before adding Silver unique constraints.
6. **Deduplication:** Group only on a confirmed key. Exact duplicate rows can collapse deterministically. Conflicting rows for one key are quarantined unless the business approves a winner rule. Candidate ordering may use Bronze `_ingested_at`, `_load_id`, and a stable tie-breaker, but verify determinism first.
7. **Reference checks:** Validate foreign keys after parent entities load or against a complete parent snapshot. Quarantine orphans; never synthesize a parent record.
8. **Hash/upsert:** Hash ordered, canonicalized Silver business values with explicit null/date/decimal representation. Insert unseen keys; update changed hashes only; preserve `ingested_at`; leave identical rows untouched.
9. **Numeric/date domains:** Reject unparseable values, negative quantities where impossible, invalid date chronology, and values outside approved precision. Use warnings for plausible outliers until domain limits are approved.
10. **Audit outcomes:** Use severity `ERROR` (reject), `WARN` (accept with quality flag), or `INFO` (nonblocking observation). Persist rule ID and rule version for each outcome.

## 5. Division-wise plan

Each mapping row below shows a **candidate** source/target pair inferred from the attachment, entity config, and division dictionary. Confirm exact live Bronze names and columns before creating targets. Key columns listed are candidates; validate the key conflicts noted.

### 5.1 Heavy Equipment Rental — prefix `rental_`

**Purpose:** Equipment, contracts, timesheets, invoices, and maintenance. Preserve operational timesheet and equipment certification history.

| Bronze source candidate | Silver target | Candidate business key | Main Silver transformation |
|---|---|---|---|
| `rental_client_master_bronze` | `rental_client_master_silver` | `client_id` | Trim IDs/names; normalize active flag; preserve Arabic text. |
| `rental_project_site_master_bronze` | `rental_project_site_master_silver` | `project_site_id` | Normalize location/status; preserve coordinates as source text unless a coordinate parser is approved. |
| `rental_yard_location_master_bronze` | `rental_yard_location_master_silver` | `yard_id` | Trim yard code and address; normalize active/status fields. |
| `rental_equipment_category_master_bronze` | `rental_equipment_category_master_silver` | `category_id` | Trim code/name; validate category references. |
| `rental_equipment_type_master_bronze` | `rental_equipment_type_master_silver` | `type_id` | Normalize type/category references. |
| `rental_equipment_operator_master_bronze` | `rental_equipment_operator_master_silver` | `operator_id` | Normalize badge ID; parse certification dates if consistently formatted. |
| `rental_equipment_fleet_master_bronze` | `rental_equipment_fleet_master_silver` | `equipment_id` | Type rates/capacity; parse certification expiry only with declared formats. |
| `rental_contract_header_bronze` | `rental_contract_header_silver` | `contract_id` | Parse start/end dates and contract value; normalize status. |
| `rental_contract_lines_bronze` | `rental_contract_lines_silver` | `contract_line_id` | Type rate/quantity fields; verify contract and equipment references. |
| `rental_daily_equipment_timesheet_bronze` | `rental_daily_equipment_timesheet_silver` | `timesheet_id` **and verify `contract_line_id` conflict** | Parse date and hour decimals; preserve sign-off and permit fields. |
| `rental_billing_invoice_bronze` | `rental_billing_invoice_silver` | `invoice_id` | Parse invoice date, totals and tax fields; canonicalize currency only under defined format. |
| `rental_equipment_maintenance_log_bronze` | `rental_equipment_maintenance_log_silver` | `maintenance_id` | Parse service date, cost, hour meter and references. |

**Business rules and checks**

- Timesheet: key is present; `end_hour_meter >= start_hour_meter`; meter and reported hour fields are nonnegative. Decreasing meters require a documented reset/rollover reason or are rejected.
- Compare meter delta (`end - start`) to reported regular/overtime operating hours. Start as warning pending operational tolerance. The attachment's 0.5–1.5 hour idle-creep band is not in the repository dictionary and needs owner approval before enforcement.
- Validate timesheet date against contract dates and verify contract, contract line, equipment, and operator relationships.
- Compare successive `hour_meter_at_service` values per equipment. A decrease is a warning/reject depending on documented meter resets.
- Parse Aramco/third-party certification expiry and flag equipment used after expiry; only block operational eligibility after safety owner approval. Preserve historical records.
- Invoice: parse money into `DECIMAL`; compare subtotal, tax, and total using the approved formula and rounding. Attachment's 1-halala variance proposal requires Finance confirmation.

### 5.2 Industrial Trading — prefix `trading_`

**Purpose:** Product catalog, supplier/warehouse, procurement, sales, deliveries, inventory, and invoices.

| Bronze source candidate | Silver target | Candidate business key | Main Silver transformation |
|---|---|---|---|
| `trading_category_master_bronze` | `trading_category_master_silver` | `category_id` | Trim and normalize category code/name. |
| `trading_supplier_master_bronze` | `trading_supplier_master_silver` | `supplier_id` | Normalize supplier code; preserve registration numbers as strings. |
| `trading_warehouse_master_bronze` | `trading_warehouse_master_silver` | `warehouse_id` | Type capacity only after unit validation; normalize location/status. |
| `trading_product_master_bronze` | `trading_product_master_silver` | `item_sku` | Normalize SKU without removing leading zeroes; parse prices/stock quantities. |
| `trading_inventory_by_warehouse_bronze` | `trading_inventory_by_warehouse_silver` | `inventory_id` or `(item_sku, warehouse_id, bin_rack_location)` verify | Decimal quantities; normalize warehouse/bin IDs. |
| `trading_purchase_order_header_bronze` | `trading_purchase_order_header_silver` | `po_id` | Parse dates and total; normalize status. |
| `trading_purchase_order_lines_bronze` | `trading_purchase_order_lines_silver` | `po_line_id` | Parse quantity, unit cost, and line total. |
| `trading_sales_order_header_bronze` | `trading_sales_order_header_silver` | `order_id` | Parse dates and order total; normalize status. |
| `trading_sales_order_lines_bronze` | `trading_sales_order_lines_silver` | `order_line_id` | Parse quantity, unit price, discount and total. |
| `trading_delivery_note_bronze` | `trading_delivery_note_silver` | `delivery_note_id` | Parse delivery date; validate order, client, site and warehouse references. |
| `trading_sales_invoice_bronze` | `trading_sales_invoice_silver` | `invoice_id` | Parse invoice date and monetary fields; retain tax identifiers as text. |

**Business rules and checks**

- Where fields exist, verify `quantity_available = quantity_on_hand - quantity_allocated`. Determine whether Silver derives `quantity_available` or flags source disagreement. Quantities must be nonnegative unless negative stock/backorders are approved.
- Validate SKU, supplier, warehouse, order, client, and site references. Confirm inventory grain; dictionary includes `inventory_id` as an attribute and may not establish a reliable unique key.
- Parse currency strings only through a documented SAR format. Reject ambiguous decimal/group separators or currency symbols that cannot be resolved.
- Reconcile order-line amount from quantity, unit price, discount, and tax according to approved formulas/rounding. Treat variances as warnings until Finance signs off tolerance.
- Validate delivered/invoiced totals against order quantities while allowing documented partial shipments, returns, and over-delivery approvals.
- The attachment claims 95 injected duplicate sales-order lines; measure in Bronze and deduplicate only by verified `order_line_id` or approved natural key.

### 5.3 Piping and Fabrication — prefix `fabrication_`

**Purpose:** Fabrication jobs, spools, BOM material, WPS, QA inspections, deliveries, and invoices.

| Bronze source candidate | Silver target | Candidate business key | Main Silver transformation |
|---|---|---|---|
| `fabrication_category_master_bronze` | `fabrication_category_master_silver` | `dimension_id` | Trim category fields. |
| `fabrication_facility_master_bronze` | `fabrication_facility_master_silver` | `facility_id` | Parse capacity/area numeric fields after unit validation; normalize approval flag. |
| `fabrication_piping_metallurgy_master_bronze` | `fabrication_piping_metallurgy_master_silver` | `material_code` | Normalize metallurgy codes; preserve standard/specification text. |
| `fabrication_welding_procedure_wps_master_bronze` | `fabrication_welding_procedure_wps_master_silver` | `wps_id` | Normalize WPS code and qualification dates/status. |
| `fabrication_piping_product_catalog_bronze` | `fabrication_piping_product_catalog_silver` | `item_sku` (verify supplemental `dimension_id`) | Normalize SKU and dimensions; parse numeric dimensions with units. |
| `fabrication_job_order_header_bronze` | `fabrication_job_order_header_silver` | `job_order_id` | Parse contract value and dates; validate site/client/facility/WPS references. |
| `fabrication_pipe_spool_tracking_lines_bronze` | `fabrication_pipe_spool_tracking_lines_silver` | `spool_id` | Normalize spool identity and status; parse diameter/weight if present. |
| `fabrication_pipe_spool_bom_component_lines_bronze` | `fabrication_pipe_spool_bom_component_lines_silver` | `bom_line_id` | Parse component quantity and unit/extended cost; preserve weld joint ID. |
| `fabrication_spool_qa_inspection_log_bronze` | `fabrication_spool_qa_inspection_log_silver` | `inspection_id` or verified composite (attachment says `spool_id`; verify multiple inspections) | Parse dates and normalize test method/result/sign-off. |
| `fabrication_delivery_note_bronze` | `fabrication_delivery_note_silver` | `delivery_note_id` | Parse delivery date/count/diameter total; validate job/site references. |
| `fabrication_sales_invoice_bronze` | `fabrication_sales_invoice_silver` | `invoice_id` | Parse invoice financials and dates; validate job/client references. |

**Business rules and checks**

- Resolve exact entity naming from current config: CSV names include `pipe_spool_tracking_lines.csv`, `pipe_spool_bom_component_lines.csv`, `spool_qa_inspection_log.csv`, while attachment names differ. Use live Bronze names as authority.
- BOM: quantities and costs parse and are nonnegative; check `extended_cost = component_quantity × unit_cost` using agreed units and decimal rounding.
- Referential checks: BOM to spool/product/material; spool to job; delivery and invoice to job/client/site.
- QA: validate inspection type, result, inspector, and sign-off fields. Do not deduplicate QA logs by `spool_id` alone because multiple hold-point inspections per spool are expected; confirm inspection log key.
- Release gate: only represent spool as released/shipped if all configured Visual/NDT/hydrostatic hold points have passing results and sign-off. QA owner must define required test types and valid results first.
- Validate WPS/metallurgy compatibility only when an approved compatibility mapping exists. Do not infer a welding qualification from free-text labels.

### 5.4 Healthcare and Medical Supplies — prefix `medical_`

**Purpose:** Medical products and services, batch inventory, clinical fleet, deployment, biomedical servicing, contracts, delivery, and billing.

| Bronze source candidate | Silver target | Candidate business key | Main Silver transformation |
|---|---|---|---|
| `medical_category_master_bronze` | `medical_category_master_silver` | `category_id` | Normalize category code/name. |
| `medical_service_catalog_bronze` | `medical_service_catalog_silver` | `service_code` | Parse standard rate; normalize pricing model/compliance standard. |
| `medical_product_catalog_bronze` | `medical_product_catalog_silver` | `product_id` | Parse prices, inventory, reorder levels; retain SFDA numbers as text. |
| `medical_ambulance_clinic_fleet_bronze` | `medical_ambulance_clinic_fleet_silver` | `unit_id` | Include supplemental `service_code`; parse rates/year; normalize deployment status. |
| `medical_batch_inventory_bronze` | `medical_batch_inventory_silver` | `batch_id` (verify product+lot grain) | Parse manufacture/expiry dates and quantities; retain release status. |
| `medical_contract_header_bronze` | `medical_contract_header_silver` | `contract_id` | Parse contract dates/value; normalize status. |
| `medical_order_and_deployment_lines_bronze` | `medical_order_and_deployment_lines_silver` | `order_line_id` | Parse quantity/duration and rate/total; preserve unit of measure. |
| `medical_biomedical_service_log_bronze` | `medical_biomedical_service_log_silver` | `service_log_id` | Parse calibration/service dates and next due date after format agreement. |
| `medical_dispatch_delivery_note_bronze` | `medical_dispatch_delivery_note_silver` | `delivery_note_id` | Parse delivery date and temperature reading; normalize handover inspection status. |
| `medical_sales_invoice_bronze` | `medical_sales_invoice_silver` | `invoice_id` | Parse invoice dates, subtotal, VAT, total; validate ZATCA UUID format if specified. |

**Business rules and checks**

- Batch: require valid batch and product relationship; `manufacture_date <= expiry_date`; quantity nonnegative. Flag expired stock; block dispatch only under approved compliance policy.
- FEFO: earliest-expiry-first applies only if this pipeline owns stock allocation. Otherwise derive `is_expired`/`expiry_risk` indicators for downstream use. The attachment’s under-90-day window is a proposed alert threshold requiring approval.
- SFDA: normalize release status against approved codes; unreleased stock must not be marked dispatchable if compliance owner confirms this rule.
- Biomedical equipment: calibration date and due date parse and are chronologically consistent. Flag overdue equipment and block deployment only under approved policy. Dictionary currently describes `next_calibration_due` as text, so accepted formats need definition.
- Dispatch temperature: validate parse and approved cold-chain range only for products requiring temperature control. Do not apply one range to all medical deliveries.
- Invoice: validate subtotal/VAT/total with transaction tax treatment and approved rounding; do not assume all products/services use one tax rule.
- Attachment claims 6 duplicate delivery notes; measure live data and verify `delivery_note_id` before deduplicating.

### 5.5 Ecotech Shutdown and Industrial Services — prefix `ecotech_`

**Purpose:** Turnaround projects, work orders, equipment mobilization, chemical usage, service execution, lab testing, and billing.

| Bronze source candidate | Silver target | Candidate business key | Main Silver transformation |
|---|---|---|---|
| `ecotech_service_discipline_master_bronze` | `ecotech_service_discipline_master_silver` | `discipline_code` | Normalize code/name. |
| `ecotech_cleanliness_standard_master_bronze` | `ecotech_cleanliness_standard_master_silver` | `standard_code` | Normalize standard identifiers; preserve source standard text. |
| `ecotech_chemical_and_pigging_catalog_bronze` | `ecotech_chemical_and_pigging_catalog_silver` | `item_id` | Normalize item and unit-of-measure fields. |
| `ecotech_specialized_fleet_master_bronze` | `ecotech_specialized_fleet_master_silver` | `equipment_id` | Validate base fleet reference and parse capacities/status. |
| `ecotech_turnaround_project_master_bronze` | `ecotech_turnaround_project_master_silver` | `project_id` | Parse dates/value; validate client/site references. |
| `ecotech_work_order_header_bronze` | `ecotech_work_order_header_silver` | `work_order_id` | Parse work dates and contract value; normalize status. |
| `ecotech_service_execution_job_lines_bronze` | `ecotech_service_execution_job_lines_silver` | `job_line_id` | Parse flushing duration and numeric readings; include supplemental target standard code. |
| `ecotech_job_chemical_consumption_lines_bronze` | `ecotech_job_chemical_consumption_lines_silver` | `consumption_line_id` | Use supplemental schema; parse dosage/cost and injection stage. |
| `ecotech_equipment_mobilization_note_bronze` | `ecotech_equipment_mobilization_note_silver` | `mobilization_note_id` | Parse mobilization dates/status; validate equipment/site. |
| `ecotech_lab_test_and_inspection_log_bronze` | `ecotech_lab_test_and_inspection_log_silver` | `test_id` | Parse sample date/particle counts; include supplemental `standard_code`. |
| `ecotech_sales_invoice_bronze` | `ecotech_sales_invoice_silver` | `invoice_id` | Parse invoice dates and amounts; validate work/project/client references. |

**Business rules and checks**

- Chemical usage: dosage, unit cost, and total cost must parse and be nonnegative. Compare total to dosage × unit cost only when units and pricing basis are compatible. Never combine liters and kilograms without an approved conversion.
- Service execution: validate job/work-order/equipment references and nonnegative duration/meter fields.
- Cleanliness results: validate particle counts as nonnegative integers; compare achieved class with target only after mapping the result format and the applicable ISO 4406/NAS 1638 ordering. The attachment’s NAS example is not a universal pass threshold.
- Allow repeated lab tests for a circuit; do not collapse them by circuit. Require a valid test ID and sample date.
- QA closeout/release checks must use an approved hold-point list and accepted outcome codes.
- Attachment claims 26 duplicate lab logs; measure and deduplicate only by verified `test_id` or an approved natural key.

### 5.6 Metro Construction and Maintenance — prefix `metro_`

**Purpose:** Projects, contracts, BOQ, progress measurements, site materials, inspections, manpower, and interim payment certificates.

| Bronze source candidate | Silver target | Candidate business key | Main Silver transformation |
|---|---|---|---|
| `metro_trade_discipline_master_bronze` | `metro_trade_discipline_master_silver` | `trade_code` | Normalize discipline code. |
| `metro_boq_bill_of_quantities_master_bronze` | `metro_boq_bill_of_quantities_master_silver` | `boq_code` | Parse planned quantities/rates and units. |
| `metro_construction_material_catalog_bronze` | `metro_construction_material_catalog_silver` | `material_id` | Parse dimensions/costs if typed in dictionary; preserve material codes. |
| `metro_skilled_manpower_master_bronze` | `metro_skilled_manpower_master_silver` | `manpower_id` | Normalize license/badge IDs and employment status. |
| `metro_construction_project_master_bronze` | `metro_construction_project_master_silver` | `project_id` | Parse dates/budget; resolve project site/client. |
| `metro_prime_contract_header_bronze` | `metro_prime_contract_header_silver` | `contract_id` (dictionary labels it FK; verify) | Parse dates and contract value; normalize contract status. |
| `metro_progress_measurement_lines_bronze` | `metro_progress_measurement_lines_silver` | `progress_line_id` | Parse quantities, rate, earned value, percentage. |
| `metro_material_site_delivery_note_bronze` | `metro_material_site_delivery_note_silver` | `delivery_note_id` | Parse delivered quantity/date; retain mill test reference and receiving status. |
| `metro_site_inspection_request_qa_log_bronze` | `metro_site_inspection_request_qa_log_silver` | `inspection_request_id` | Parse inspection date and normalize type/result. |
| `metro_interim_payment_certificate_invoice_bronze` | `metro_interim_payment_certificate_invoice_silver` | `ipc_invoice_id` (dictionary marks attribute; verify uniqueness) | Parse gross, retention, net, VAT, and payable amounts. |

**Business rules and checks**

- Progress: quantities are nonnegative; progress percentage is within 0–100 unless cumulative/variation rules allow otherwise. Compare installed cumulative quantity with planned BOQ quantity and earned value with quantity × unit rate, accounting for approved changes.
- Materials: delivered quantity is nonnegative; validate project/contract/site/material references. Do not reject quantities above plan until variation-order policy is represented.
- IPC: reconcile gross work done, contract-specific retention, net subtotal, VAT, and payable amount in the approved calculation order. Attachment’s 10% retention and 15% VAT are proposals, not universal constants; use contract/tax configuration and Finance approval.
- Concrete transit: dictionary/source fields must include dispatch and arrival timestamps before calculating duration. If available, apply a project-approved threshold; attachment’s 90 minutes is unverified.
- QA inspections: require valid request key/date/type/result and project/contract reference. Status values need an approved code set.
- Attachment claims 12 duplicate material delivery slips; measure actual data and verify key before deduplicating.

## 6. Shared entities and cross-division naming

`client_master` and `project_site_master` are configured in multiple division loaders. Because each Bronze loader writes to its own target name/prefix, inspect live schemas. Choose one of these models before Silver DDL:

1. **Division-scoped copies:** `rental_client_master_silver`, `trading_client_master_silver`, etc., each with their source-specific provenance; simplest mapping and isolated ownership.
2. **Conformed shared entities:** one `client_master_silver` and `project_site_master_silver`, with explicit source precedence, conflict resolution, and multi-source lineage. Do not let separate division loads overwrite each other without those rules.

Do not mix the two models. Preserve Arabic names and identifiers. Normalize only safe text whitespace; do not case-fold legal identifiers or strip leading zeros.

## 7. Rejects, warnings, and rule records

For each outcome, record `batch_id`, source table, source key if available, source row lineage, `rule_id`, rule version, severity, reason, and raw row JSON (with approved retention/access limits).

- **ERROR:** Exclude from trusted Silver and insert a reject record. Examples: missing required key, invalid required date/decimal, impossible date ordering, or an approved safety/legal block.
- **WARN:** Accept with a quality flag and warning record. Examples: plausible meter variance, financial arithmetic variance before tolerance approval, unknown but retained legacy status if owner permits.
- **INFO:** Record exact duplicate removal, normalized formatting, or other nonblocking outcomes.

Reject records must be idempotent on retry. Keep validation rejects separate from ETL/system errors. No rule should silently alter the raw Bronze value; derived fields must be documented and reproducible.

## 8. Processing, checkpoints, and audit

Add a separate Silver CLI/package. Support full load, incremental load, division/entity selection, dry-run/profile, resume, and controlled rebuild.

- Read with keyset pagination, not large `OFFSET` scans. Candidate cursor: `(_ingested_at, _load_id, verified_key)` after confirming it is unique and indexed.
- Initial safe strategy: full keyset scan with hash comparison. Incremental watermark on Bronze `_ingested_at` is allowed only after confirming late-arrival and immutability behavior. Hash comparison cannot find changes in rows not read.
- Start with configurable 5,000-row chunks and benchmark. Process parse/validation/dedup/hash/upsert/reject/checkpoint as one atomic transaction when on one MySQL instance.
- On failure, rollback the chunk, record error, retain last committed cursor, and resume safely. Store mapping/transformation version in entity state; version changes trigger configured replay.
- `etl_silver_batch` counts scanned, inserted, updated, unchanged, duplicate, rejected, warned, and failed rows. `etl_silver_entity_state` stores status, cursor, and version.

Canonical hash contract: ordered business columns, explicit null representation, normalized decimal/date/boolean representation, stable encoding and unambiguous delimiters/length-prefix. Exclude audit timestamps and source-file fields unless explicitly modeled as business attributes.

## 9. Reconciliation and rollout

For each entity, reconcile source rows read with accepted distinct rows, exact duplicates removed, and rejects:

```text
source_rows_read = accepted_distinct_rows + exact_duplicate_rows_removed + rejected_rows
```

Warnings are a subset of accepted rows. Define how incremental skipped rows are counted. Verify key uniqueness, nulls, conversion rates, references, aggregate quantities/amounts, and domain-rule outcomes. Use decimal arithmetic. Default to exact equality after approved rounding until Finance approves a tolerance.

Roll out in this order: live inventory/profile → approved manifest → Silver/control DDL → one master + one transaction pilot → reconciliation sign-off → division-by-division rollout → scheduled incremental loads. Keep full rebuild and rollback instructions that never modify Bronze.

## 10. Definition of done

- Actual Bronze tables and the final in-scope list are documented; attachment 65 vs configured 77 is reconciled.
- Every entity has approved source/target names, column mappings, types, key, transformations, and reject/warning rules.
- Silver and control schemas initialize repeatably without altering Bronze or Bronze checkpoints.
- Full/incremental runs are idempotent; retry/resume does not lose or duplicate accepted rows.
- Hashes are deterministic; unchanged Silver rows are not mutated.
- Division-specific quality metrics and reconciliation are signed off before production scheduling.
- Operators have run, resume, inspect, and rebuild instructions.

## 11. Decisions requiring data-owner confirmation

1. Actual live Bronze names and whether final scope is 65, 77, or another count.
2. Business keys, especially rental timesheet dual key labels, trading inventory grain, fabrication QA log grain, and Metro IPC key.
3. Division-scoped versus shared Silver client/site entities.
4. Duplicate survivor rules and conflict handling.
5. Approval of attachment-only thresholds: meter creep, medical 90-day warning, QA hold-point requirements, concrete 90-minute transit, Metro retention/VAT formulas, and financial rounding tolerances.
6. MySQL topology, Silver schedule, reject-data retention, and alerting requirements.
