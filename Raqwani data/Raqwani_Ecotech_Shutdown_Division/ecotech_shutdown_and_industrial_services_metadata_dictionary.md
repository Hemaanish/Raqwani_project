# Yahya Ahmed Raqwani Co. Ltd. - Division 5: Ecotech Shutdown and Industrial Services
## Data Dictionary & Column Metadata

This document provides the complete schema metadata, technical data types, key constraints, functional descriptions, and business justifications for every table and column in **Ecotech Shutdown and Industrial Services**.

---

### Table: `ecotech_chemical_and_pigging_catalog.csv`
**Classification:** Transaction Table | **Columns:** 14

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `item_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item id attribute. | Required for operational execution, workflow management, and reporting. |
| `item_category` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item category attribute. | Required for operational execution, workflow management, and reporting. |
| `item_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item name attribute. | Required for operational execution, workflow management, and reporting. |
| `technical_grade_or_spec` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the technical grade or spec attribute. | Required for operational execution, workflow management, and reporting. |
| `un_hazmat_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the un hazmat code attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_of_measure` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the unit of measure attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_cost_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): unit_cost_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `unit_price_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `quantity_on_hand` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Total physical units currently located inside warehouse/depot bins. | Reflects audited physical stock residing on shelves, racks, and laydown yards. |
| `quantity_allocated` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Stock committed to active sales orders or ongoing project mobilizations. | Locks inventory to prevent double-booking while awaiting staging and dispatch. |
| `quantity_available` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Net unreserved stock immediately free for quotation or assignment. | Primary operational metric: `quantity_available = quantity_on_hand - quantity_allocated`. |
| `quantity_consumed_ytd` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Cumulative quantity sold or consumed year-to-date in current fiscal year. | Informs supply chain replenishment velocity, annual demand forecasting, and turnover ratios. |
| `reorder_level_qty` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Minimum stock threshold triggering automated purchase replenishment. | Guarantees continuous stock availability accounting for international supplier lead times. |
| `stock_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for stock. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `ecotech_cleanliness_standard_master.csv`
**Classification:** Transaction Table | **Columns:** 6

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `standard_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the standard code attribute. | Required for operational execution, workflow management, and reporting. |
| `standard_family` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the standard family attribute. | Required for operational execution, workflow management, and reporting. |
| `cleanliness_level` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the cleanliness level attribute. | Required for operational execution, workflow management, and reporting. |
| `particle_count_range_per_100ml` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (particle_count_range_per_100ml). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `equivalent_iso_4406` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the equivalent iso 4406 attribute. | Required for operational execution, workflow management, and reporting. |
| `application_domain` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the application domain attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `ecotech_equipment_mobilization_note.csv`
**Classification:** Master Table | **Columns:** 14

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `mobilization_note_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction mobilization_note_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `work_order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES work_order_header(work_order_id)` | NO | Foreign key referencing master agreement header (work_order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `destination_plant_site` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the destination plant site attribute. | Required for operational execution, workflow management, and reporting. |
| `dispatch_depot_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the dispatch depot id attribute. | Required for operational execution, workflow management, and reporting. |
| `dispatch_depot_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the dispatch depot name attribute. | Required for operational execution, workflow management, and reporting. |
| `mobilized_equipment_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the mobilized equipment id attribute. | Required for operational execution, workflow management, and reporting. |
| `mobilized_equipment_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the mobilized equipment name attribute. | Required for operational execution, workflow management, and reporting. |
| `transport_lowbed_plate` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the transport lowbed plate attribute. | Required for operational execution, workflow management, and reporting. |
| `driver_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the driver name attribute. | Required for operational execution, workflow management, and reporting. |
| `hazmat_chemical_permit_no` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the hazmat chemical permit no attribute. | Required for operational execution, workflow management, and reporting. |
| `site_entry_security_gate_pass` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the site entry security gate pass attribute. | Required for operational execution, workflow management, and reporting. |
| `mobilization_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for mobilization. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `ecotech_lab_test_and_inspection_log.csv`
**Classification:** Transaction Table | **Columns:** 15

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `test_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction test_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `work_order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES work_order_header(work_order_id)` | NO | Foreign key referencing master agreement header (work_order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `circuit_loop_tag` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the circuit loop tag attribute. | Required for operational execution, workflow management, and reporting. |
| `sample_point_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the sample point description attribute. | Required for operational execution, workflow management, and reporting. |
| `sample_test_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for sample test. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `particle_count_4um_per_ml` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (particle_count_4um_per_ml). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `particle_count_6um_per_ml` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (particle_count_6um_per_ml). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `particle_count_14um_per_ml` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (particle_count_14um_per_ml). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `achieved_iso4406_code` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Fluid particulate cleanliness classification rating code. | Verifies that lube/seal oil meets turbine manufacturer warranty thresholds (e.g. NAS 5/6). |
| `achieved_nas_1638_class` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Fluid particulate cleanliness classification rating code. | Verifies that lube/seal oil meets turbine manufacturer warranty thresholds (e.g. NAS 5/6). |
| `moisture_content_karl_fischer_ppm` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the moisture content karl fischer ppm attribute. | Required for operational execution, workflow management, and reporting. |
| `gravimetric_patch_test_result` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the gravimetric patch test result attribute. | Required for operational execution, workflow management, and reporting. |
| `test_verdict` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the test verdict attribute. | Required for operational execution, workflow management, and reporting. |
| `client_qa_inspector_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client qa inspector name attribute. | Required for operational execution, workflow management, and reporting. |
| `inspector_badge_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inspector badge number attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `ecotech_sales_invoice.csv`
**Classification:** Transaction Table | **Columns:** 14

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `invoice_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction invoice_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `invoice_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the invoice number attribute. | Required for operational execution, workflow management, and reporting. |
| `invoice_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for invoice. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `work_order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES work_order_header(work_order_id)` | NO | Foreign key referencing master agreement header (work_order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `turnaround_project_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the turnaround project name attribute. | Required for operational execution, workflow management, and reporting. |
| `milestone_billing_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the milestone billing description attribute. | Required for operational execution, workflow management, and reporting. |
| `subtotal_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `vat_15_percent_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Standard 15% Value Added Tax (VAT) amount in SAR. | Mandatory statutory compliance with ZATCA electronic tax regulations for B2B transactions. |
| `total_invoice_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `client_ses_or_po_reference` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Aramco Service Entry Sheet (SES) approved document reference. | Client-approved proof of delivery; prerequisite for SAP billing and invoice release. |
| `zatca_qr_uuid` | `VARCHAR(100)` | `ATTRIBUTE` | NO | Cryptographic ZATCA Phase-2 e-Invoicing Universally Unique Identifier. | Required for cryptographic invoice stamping, government portal clearance, and ZATCA audits. |
| `payment_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for payment. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `ecotech_service_discipline_master.csv`
**Classification:** Master Table | **Columns:** 6

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `discipline_code` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Standard industrial service discipline code. | Primary Key organizing engineering capabilities (N2 leak testing, HVOF, chemical cleaning). |
| `discipline_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the discipline name attribute. | Required for operational execution, workflow management, and reporting. |
| `service_category` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the service category attribute. | Required for operational execution, workflow management, and reporting. |
| `governing_standard` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the governing standard attribute. | Required for operational execution, workflow management, and reporting. |
| `execution_methodology` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the execution methodology attribute. | Required for operational execution, workflow management, and reporting. |
| `typical_applications` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the typical applications attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `ecotech_service_execution_job_lines.csv`
**Classification:** Transaction Table | **Columns:** 13

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `job_line_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique surrogate primary key for this transaction line item. | Enables granular line-level pricing, batch allocation, and individual status tracking. |
| `work_order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES work_order_header(work_order_id)` | NO | Foreign key referencing master agreement header (work_order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `circuit_loop_tag` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the circuit loop tag attribute. | Required for operational execution, workflow management, and reporting. |
| `circuit_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the circuit description attribute. | Required for operational execution, workflow management, and reporting. |
| `system_volume_liters` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the system volume liters attribute. | Required for operational execution, workflow management, and reporting. |
| `reynolds_number_achieved` | `INT` | `ATTRIBUTE` | NO | Hydrodynamic Reynolds Number (Re) achieved during flushing circulation. | Turbulent flow (Re > 4,000) is mandatory under API 614 / SAES to scour particulate from piping. |
| `circulation_temperature_celsius` | `DECIMAL(5,2)` | `ATTRIBUTE` | NO | Monitored temperature in degrees Celsius. | Ensures circulation fluid viscosity remains optimal or verifies pharmaceutical cold-chain (2-8C). |
| `flushing_duration_hours` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (flushing_duration_hours). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `chemical_dosage_or_flushing_medium` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the chemical dosage or flushing medium attribute. | Required for operational execution, workflow management, and reporting. |
| `pre_cleaning_condition` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the pre cleaning condition attribute. | Required for operational execution, workflow management, and reporting. |
| `target_cleanliness_spec` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the target cleanliness spec attribute. | Required for operational execution, workflow management, and reporting. |
| `achieved_cleanliness_level` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the achieved cleanliness level attribute. | Required for operational execution, workflow management, and reporting. |
| `circuit_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for circuit. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `ecotech_specialized_fleet_master.csv`
**Classification:** Master Table | **Columns:** 12

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `equipment_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES equipment_fleet_master(equipment_id)` | NO | Foreign key referencing serialized machinery unit. | Associates timesheets, maintenance downtime, and billing directly to physical assets. |
| `discipline_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the discipline code attribute. | Required for operational execution, workflow management, and reporting. |
| `equipment_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the equipment name attribute. | Required for operational execution, workflow management, and reporting. |
| `make_model` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the make model attribute. | Required for operational execution, workflow management, and reporting. |
| `rated_capacity_and_spec` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the rated capacity and spec attribute. | Required for operational execution, workflow management, and reporting. |
| `power_rating_and_atex` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the power rating and atex attribute. | Required for operational execution, workflow management, and reporting. |
| `year_commissioned` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the year commissioned attribute. | Required for operational execution, workflow management, and reporting. |
| `depot_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the depot id attribute. | Required for operational execution, workflow management, and reporting. |
| `depot_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the depot name attribute. | Required for operational execution, workflow management, and reporting. |
| `rental_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for rental. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |
| `daily_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `monthly_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |

---

### Table: `ecotech_turnaround_project_master.csv`
**Classification:** Master Table | **Columns:** 7

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `project_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project id attribute. | Required for operational execution, workflow management, and reporting. |
| `project_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project name attribute. | Required for operational execution, workflow management, and reporting. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `location` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the location attribute. | Required for operational execution, workflow management, and reporting. |
| `turnaround_scope` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the turnaround scope attribute. | Required for operational execution, workflow management, and reporting. |
| `execution_year` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the execution year attribute. | Required for operational execution, workflow management, and reporting. |
| `lead_contractor` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the lead contractor attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `ecotech_work_order_header.csv`
**Classification:** Transaction Table | **Columns:** 15

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `work_order_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction work_order_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `work_order_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the work order number attribute. | Required for operational execution, workflow management, and reporting. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `turnaround_project_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the turnaround project id attribute. | Required for operational execution, workflow management, and reporting. |
| `turnaround_project_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the turnaround project name attribute. | Required for operational execution, workflow management, and reporting. |
| `plant_unit_area` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the plant unit area attribute. | Required for operational execution, workflow management, and reporting. |
| `primary_discipline_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the primary discipline code attribute. | Required for operational execution, workflow management, and reporting. |
| `service_scope_title` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the service scope title attribute. | Required for operational execution, workflow management, and reporting. |
| `assigned_project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `assigned_project_site_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the assigned project site name attribute. | Required for operational execution, workflow management, and reporting. |
| `start_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for start. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `end_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for end. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `total_contract_value_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `work_order_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for work_order. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

