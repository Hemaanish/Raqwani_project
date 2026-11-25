# Yahya Ahmed Raqwani Co. Ltd. - Division 4: Healthcare and Medical Supplies
## Data Dictionary & Column Metadata

This document provides the complete schema metadata, technical data types, key constraints, functional descriptions, and business justifications for every table and column in **Healthcare and Medical Supplies**.

---

### Table: `medical_ambulance_clinic_fleet.csv`
**Classification:** Master Table | **Columns:** 12

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `unit_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique asset identifier for capital fleet machinery, vehicles, and portable units. | Primary Key linking physical serial numbers, GPS tags, maintenance logs, and rental contracts. |
| `unit_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the unit type attribute. | Required for operational execution, workflow management, and reporting. |
| `make_model_or_size` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the make model or size attribute. | Required for operational execution, workflow management, and reporting. |
| `plate_or_serial_no` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the plate or serial no attribute. | Required for operational execution, workflow management, and reporting. |
| `year_commissioned` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the year commissioned attribute. | Required for operational execution, workflow management, and reporting. |
| `compliance_rating` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the compliance rating attribute. | Required for operational execution, workflow management, and reporting. |
| `onboard_key_equipment` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the onboard key equipment attribute. | Required for operational execution, workflow management, and reporting. |
| `assigned_depot_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the assigned depot id attribute. | Required for operational execution, workflow management, and reporting. |
| `assigned_depot_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the assigned depot name attribute. | Required for operational execution, workflow management, and reporting. |
| `rental_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for rental. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |
| `daily_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `monthly_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |

---

### Table: `medical_batch_inventory.csv`
**Classification:** Transaction Table | **Columns:** 11

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `batch_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique batch/lot tracking code. | Primary Key mandatory for pharmaceutical/medical expiration tracking and SFDA recall traceability. |
| `product_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES product_catalog(product_id)` | NO | Foreign key referencing medical or piping product catalog. | Associates dispatch orders, batches, and QA records with authorized catalog items. |
| `product_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the product name attribute. | Required for operational execution, workflow management, and reporting. |
| `warehouse_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES warehouse_master(warehouse_id)` | NO | Foreign key referencing physical warehouse depot. | Identifies stocking location, dispatch point, and regional inventory custody. |
| `warehouse_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the warehouse name attribute. | Required for operational execution, workflow management, and reporting. |
| `batch_lot_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the batch lot number attribute. | Required for operational execution, workflow management, and reporting. |
| `manufacture_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for manufacture. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `expiry_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for expiry. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `batch_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (batch_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `sfda_release_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Food and Drug Authority (SFDA) Medical Device Authorization code. | Mandatory legal clearance for marketing, distributing, and operating medical equipment in KSA. |
| `storage_temp_verified_celsius` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the storage temp verified celsius attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `medical_biomedical_service_log.csv`
**Classification:** Transaction Table | **Columns:** 12

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `service_log_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction service_log_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `product_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES product_catalog(product_id)` | NO | Foreign key referencing medical or piping product catalog. | Associates dispatch orders, batches, and QA records with authorized catalog items. |
| `device_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the device name attribute. | Required for operational execution, workflow management, and reporting. |
| `serial_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the serial number attribute. | Required for operational execution, workflow management, and reporting. |
| `installed_location` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the installed location attribute. | Required for operational execution, workflow management, and reporting. |
| `calibration_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for calibration. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `next_calibration_due` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the next calibration due attribute. | Required for operational execution, workflow management, and reporting. |
| `test_equipment_used` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the test equipment used attribute. | Required for operational execution, workflow management, and reporting. |
| `calibration_standard` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the calibration standard attribute. | Required for operational execution, workflow management, and reporting. |
| `inspection_result` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inspection result attribute. | Required for operational execution, workflow management, and reporting. |
| `biomedical_engineer_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the biomedical engineer name attribute. | Required for operational execution, workflow management, and reporting. |
| `sfda_cert_number` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Food and Drug Authority (SFDA) Medical Device Authorization code. | Mandatory legal clearance for marketing, distributing, and operating medical equipment in KSA. |

---

### Table: `medical_category_master.csv`
**Classification:** Master Table | **Columns:** 5

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `category_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique category/dimension taxonomy code. | Primary Key classifying products, equipment, and services into structured domains. |
| `category_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the category name attribute. | Required for operational execution, workflow management, and reporting. |
| `category_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the category description attribute. | Required for operational execution, workflow management, and reporting. |
| `sfda_classification` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Food and Drug Authority (SFDA) Medical Device Authorization code. | Mandatory legal clearance for marketing, distributing, and operating medical equipment in KSA. |
| `typical_clients` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the typical clients attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `medical_contract_header.csv`
**Classification:** Transaction Table | **Columns:** 12

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `contract_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contract number attribute. | Required for operational execution, workflow management, and reporting. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `contract_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contract type attribute. | Required for operational execution, workflow management, and reporting. |
| `scope_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the scope description attribute. | Required for operational execution, workflow management, and reporting. |
| `assigned_project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `assigned_project_site_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the assigned project site name attribute. | Required for operational execution, workflow management, and reporting. |
| `start_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for start. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `end_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for end. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `total_contract_value_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `contract_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for contract. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `medical_dispatch_delivery_note.csv`
**Classification:** Transaction Table | **Columns:** 13

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `delivery_note_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction delivery_note_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `delivery_note_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the delivery note number attribute. | Required for operational execution, workflow management, and reporting. |
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `destination_site_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the destination site name attribute. | Required for operational execution, workflow management, and reporting. |
| `dispatch_depot_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the dispatch depot id attribute. | Required for operational execution, workflow management, and reporting. |
| `dispatch_depot_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the dispatch depot name attribute. | Required for operational execution, workflow management, and reporting. |
| `delivery_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for delivery. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `transport_vehicle_plate` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the transport vehicle plate attribute. | Required for operational execution, workflow management, and reporting. |
| `driver_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the driver name attribute. | Required for operational execution, workflow management, and reporting. |
| `temperature_datalogger_check` | `DECIMAL(5,2)` | `ATTRIBUTE` | NO | Monitored temperature in degrees Celsius. | Ensures circulation fluid viscosity remains optimal or verifies pharmaceutical cold-chain (2-8C). |
| `handover_inspection_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for handover_inspection. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `medical_order_and_deployment_lines.csv`
**Classification:** Transaction Table | **Columns:** 11

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `order_line_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique surrogate primary key for this transaction line item. | Enables granular line-level pricing, batch allocation, and individual status tracking. |
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `line_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the line type attribute. | Required for operational execution, workflow management, and reporting. |
| `reference_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the reference id attribute. | Required for operational execution, workflow management, and reporting. |
| `item_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item description attribute. | Required for operational execution, workflow management, and reporting. |
| `batch_lot_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the batch lot number attribute. | Required for operational execution, workflow management, and reporting. |
| `quantity_or_duration` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (quantity_or_duration). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `unit_of_measure` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the unit of measure attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `line_total_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `deployment_location` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the deployment location attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `medical_product_catalog.csv`
**Classification:** Transaction Table | **Columns:** 17

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `product_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique product catalog identifier. | Primary Key identifying industrial piping components, medical devices, or clinical SKUs. |
| `category_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES category_master(category_id)` | NO | Foreign key referencing parent category. | Enables hierarchical taxonomy roll-ups and reporting categorization. |
| `category_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the category name attribute. | Required for operational execution, workflow management, and reporting. |
| `brand_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the brand name attribute. | Required for operational execution, workflow management, and reporting. |
| `product_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the product name attribute. | Required for operational execution, workflow management, and reporting. |
| `model_or_sku` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the model or sku attribute. | Required for operational execution, workflow management, and reporting. |
| `sfda_mdma_number` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Food and Drug Authority (SFDA) Medical Device Authorization code. | Mandatory legal clearance for marketing, distributing, and operating medical equipment in KSA. |
| `storage_condition` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the storage condition attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_of_measure` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the unit of measure attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_cost_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): unit_cost_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `unit_price_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `quantity_on_hand` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Total physical units currently located inside warehouse/depot bins. | Reflects audited physical stock residing on shelves, racks, and laydown yards. |
| `quantity_allocated` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Stock committed to active sales orders or ongoing project mobilizations. | Locks inventory to prevent double-booking while awaiting staging and dispatch. |
| `quantity_available` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Net unreserved stock immediately free for quotation or assignment. | Primary operational metric: `quantity_available = quantity_on_hand - quantity_allocated`. |
| `quantity_sold_ytd` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Cumulative quantity sold or consumed year-to-date in current fiscal year. | Informs supply chain replenishment velocity, annual demand forecasting, and turnover ratios. |
| `reorder_level_qty` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Minimum stock threshold triggering automated purchase replenishment. | Guarantees continuous stock availability accounting for international supplier lead times. |
| `stock_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for stock. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `medical_sales_invoice.csv`
**Classification:** Transaction Table | **Columns:** 13

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `invoice_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction invoice_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `invoice_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the invoice number attribute. | Required for operational execution, workflow management, and reporting. |
| `invoice_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for invoice. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `billing_period_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the billing period description attribute. | Required for operational execution, workflow management, and reporting. |
| `subtotal_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `vat_15_percent_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Standard 15% Value Added Tax (VAT) amount in SAR. | Mandatory statutory compliance with ZATCA electronic tax regulations for B2B transactions. |
| `total_invoice_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `client_ses_or_po_reference` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Aramco Service Entry Sheet (SES) approved document reference. | Client-approved proof of delivery; prerequisite for SAP billing and invoice release. |
| `zatca_qr_uuid` | `VARCHAR(100)` | `ATTRIBUTE` | NO | Cryptographic ZATCA Phase-2 e-Invoicing Universally Unique Identifier. | Required for cryptographic invoice stamping, government portal clearance, and ZATCA audits. |
| `payment_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for payment. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `medical_service_catalog.csv`
**Classification:** Transaction Table | **Columns:** 8

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `service_code` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Standard medical service offering code. | Primary Key defining specialized turnkey ambulance and rig clinic rental services. |
| `service_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the service name attribute. | Required for operational execution, workflow management, and reporting. |
| `service_category` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the service category attribute. | Required for operational execution, workflow management, and reporting. |
| `compliance_standard` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the compliance standard attribute. | Required for operational execution, workflow management, and reporting. |
| `pricing_model` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the pricing model attribute. | Required for operational execution, workflow management, and reporting. |
| `standard_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `crew_included` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the crew included attribute. | Required for operational execution, workflow management, and reporting. |
| `description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the description attribute. | Required for operational execution, workflow management, and reporting. |

---

