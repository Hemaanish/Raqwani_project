# Yahya Ahmed Raqwani Co. Ltd. - Division 6: Metro Construction and Maintenance
## Data Dictionary & Column Metadata

This document provides the complete schema metadata, technical data types, key constraints, functional descriptions, and business justifications for every table and column in **Metro Construction and Maintenance**.

---

### Table: `metro_boq_bill_of_quantities_master.csv`
**Classification:** Master Table | **Columns:** 6

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `boq_code` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Standardized Bill of Quantities trade item code. | Primary Key defining contractual work scopes, standard unit rates, and progress measurement. |
| `trade_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the trade code attribute. | Required for operational execution, workflow management, and reporting. |
| `item_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item description attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_of_measure` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the unit of measure attribute. | Required for operational execution, workflow management, and reporting. |
| `standard_unit_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `engineering_spec_reference` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the engineering spec reference attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `metro_construction_material_catalog.csv`
**Classification:** Transaction Table | **Columns:** 13

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `material_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique material SKU code for construction and civil commodities. | Primary Key tracking civil raw materials, structural steel, and MEP equipment inventory. |
| `trade_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the trade code attribute. | Required for operational execution, workflow management, and reporting. |
| `material_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the material name attribute. | Required for operational execution, workflow management, and reporting. |
| `spec_standard` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the spec standard attribute. | Required for operational execution, workflow management, and reporting. |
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

### Table: `metro_construction_project_master.csv`
**Classification:** Master Table | **Columns:** 8

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `project_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project id attribute. | Required for operational execution, workflow management, and reporting. |
| `project_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project name attribute. | Required for operational execution, workflow management, and reporting. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `project_location` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project location attribute. | Required for operational execution, workflow management, and reporting. |
| `primary_sector` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the primary sector attribute. | Required for operational execution, workflow management, and reporting. |
| `contract_scope_summary` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contract scope summary attribute. | Required for operational execution, workflow management, and reporting. |
| `governing_contractor` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the governing contractor attribute. | Required for operational execution, workflow management, and reporting. |
| `iso_certifications` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the iso certifications attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `metro_interim_payment_certificate_invoice.csv`
**Classification:** Transaction Table | **Columns:** 15

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `ipc_invoice_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the ipc invoice id attribute. | Required for operational execution, workflow management, and reporting. |
| `invoice_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the invoice number attribute. | Required for operational execution, workflow management, and reporting. |
| `invoice_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for invoice. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `project_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project name attribute. | Required for operational execution, workflow management, and reporting. |
| `gross_work_done_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): gross_work_done_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `contract_retention_10_percent_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Contract retention amount withheld (typically 10%) in SAR. | Secures defect liability warranty and ensures complete contractual handover compliance. |
| `net_subtotal_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `vat_15_percent_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Standard 15% Value Added Tax (VAT) amount in SAR. | Mandatory statutory compliance with ZATCA electronic tax regulations for B2B transactions. |
| `total_amount_payable_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `client_ses_or_po_reference` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Aramco Service Entry Sheet (SES) approved document reference. | Client-approved proof of delivery; prerequisite for SAP billing and invoice release. |
| `zatca_qr_uuid` | `VARCHAR(100)` | `ATTRIBUTE` | NO | Cryptographic ZATCA Phase-2 e-Invoicing Universally Unique Identifier. | Required for cryptographic invoice stamping, government portal clearance, and ZATCA audits. |
| `payment_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for payment. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `metro_material_site_delivery_note.csv`
**Classification:** Transaction Table | **Columns:** 14

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `delivery_note_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction delivery_note_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `delivery_note_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the delivery note number attribute. | Required for operational execution, workflow management, and reporting. |
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `destination_project_site` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the destination project site attribute. | Required for operational execution, workflow management, and reporting. |
| `material_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the material id attribute. | Required for operational execution, workflow management, and reporting. |
| `material_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the material name attribute. | Required for operational execution, workflow management, and reporting. |
| `delivered_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (delivered_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `unit_of_measure` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the unit of measure attribute. | Required for operational execution, workflow management, and reporting. |
| `delivery_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for delivery. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `carrier_truck_plate` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the carrier truck plate attribute. | Required for operational execution, workflow management, and reporting. |
| `driver_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the driver name attribute. | Required for operational execution, workflow management, and reporting. |
| `mill_test_certificate_ref` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the mill test certificate ref attribute. | Required for operational execution, workflow management, and reporting. |
| `site_receiving_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for site_receiving. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `metro_prime_contract_header.csv`
**Classification:** Transaction Table | **Columns:** 14

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `contract_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contract number attribute. | Required for operational execution, workflow management, and reporting. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `project_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project id attribute. | Required for operational execution, workflow management, and reporting. |
| `project_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project name attribute. | Required for operational execution, workflow management, and reporting. |
| `contract_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contract type attribute. | Required for operational execution, workflow management, and reporting. |
| `assigned_project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `assigned_project_site_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the assigned project site name attribute. | Required for operational execution, workflow management, and reporting. |
| `start_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for start. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `end_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for end. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `total_contract_value_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `performance_bond_bank` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the performance bond bank attribute. | Required for operational execution, workflow management, and reporting. |
| `contract_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for contract. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `metro_progress_measurement_lines.csv`
**Classification:** Transaction Table | **Columns:** 11

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `progress_line_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique surrogate primary key for this transaction line item. | Enables granular line-level pricing, batch allocation, and individual status tracking. |
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `boq_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the boq code attribute. | Required for operational execution, workflow management, and reporting. |
| `item_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item description attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_of_measure` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the unit of measure attribute. | Required for operational execution, workflow management, and reporting. |
| `contract_planned_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (contract_planned_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `installed_cumulative_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (installed_cumulative_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `unit_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `earned_value_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): earned_value_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `progress_percentage` | `DECIMAL(5,2)` | `ATTRIBUTE` | NO | Cumulative physical completion percentage verified on site. | Used in Earned Value Management (EVM) to determine billable progress against BOQ lines. |
| `measurement_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for measurement. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `metro_site_inspection_request_qa_log.csv`
**Classification:** Transaction Table | **Columns:** 10

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `inspection_request_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction inspection_request_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `project_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project name attribute. | Required for operational execution, workflow management, and reporting. |
| `inspection_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inspection type attribute. | Required for operational execution, workflow management, and reporting. |
| `inspection_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for inspection. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `inspection_location` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inspection location attribute. | Required for operational execution, workflow management, and reporting. |
| `inspection_result` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inspection result attribute. | Required for operational execution, workflow management, and reporting. |
| `consultant_remarks` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the consultant remarks attribute. | Required for operational execution, workflow management, and reporting. |
| `lead_consultant_inspector` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the lead consultant inspector attribute. | Required for operational execution, workflow management, and reporting. |
| `inspector_badge_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inspector badge id attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `metro_skilled_manpower_master.csv`
**Classification:** Master Table | **Columns:** 10

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `manpower_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique personnel code for certified construction engineers and supervisors. | Primary Key linking professional engineering licenses (SCE) and Aramco SAPMT badges to projects. |
| `full_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the full name attribute. | Required for operational execution, workflow management, and reporting. |
| `job_title` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the job title attribute. | Required for operational execution, workflow management, and reporting. |
| `trade_discipline_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the trade discipline code attribute. | Required for operational execution, workflow management, and reporting. |
| `professional_credentials` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the professional credentials attribute. | Required for operational execution, workflow management, and reporting. |
| `aramco_or_sce_badge_number` | `VARCHAR(100)` | `ATTRIBUTE` | NO | Regulatory credential or authority reference: aramco_or_sce_badge_number. | Mandatory documentation ensuring strict statutory, oilfield, and environmental compliance. |
| `current_assigned_project_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the current assigned project id attribute. | Required for operational execution, workflow management, and reporting. |
| `assigned_project_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the assigned project name attribute. | Required for operational execution, workflow management, and reporting. |
| `employment_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for employment. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |
| `monthly_payroll_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): monthly_payroll_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |

---

### Table: `metro_trade_discipline_master.csv`
**Classification:** Master Table | **Columns:** 5

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `trade_code` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Standard construction trade code. | Primary Key structuring civil, steel, MEP, and security fencing scopes of work. |
| `trade_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the trade name attribute. | Required for operational execution, workflow management, and reporting. |
| `division_sector` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the division sector attribute. | Required for operational execution, workflow management, and reporting. |
| `governing_standard` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the governing standard attribute. | Required for operational execution, workflow management, and reporting. |
| `description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the description attribute. | Required for operational execution, workflow management, and reporting. |

---

