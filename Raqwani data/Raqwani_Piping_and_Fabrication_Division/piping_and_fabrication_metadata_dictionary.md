# Yahya Ahmed Raqwani Co. Ltd. - Division 3: Piping and Fabrication
## Data Dictionary & Column Metadata

This document provides the complete schema metadata, technical data types, key constraints, functional descriptions, and business justifications for every table and column in **Piping and Fabrication**.

---

### Table: `fabrication_category_master.csv`
**Classification:** Master Table | **Columns:** 5

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `dimension_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique category/dimension taxonomy code. | Primary Key classifying products, equipment, and services into structured domains. |
| `dimension_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the dimension name attribute. | Required for operational execution, workflow management, and reporting. |
| `tagline` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the tagline attribute. | Required for operational execution, workflow management, and reporting. |
| `description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the description attribute. | Required for operational execution, workflow management, and reporting. |
| `key_elements` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the key elements attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `fabrication_delivery_note.csv`
**Classification:** Transaction Table | **Columns:** 12

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `delivery_note_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction delivery_note_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `delivery_note_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the delivery note number attribute. | Required for operational execution, workflow management, and reporting. |
| `job_order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES job_order_header(job_order_id)` | NO | Foreign key referencing master agreement header (job_order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `destination_project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `dispatch_facility_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the dispatch facility id attribute. | Required for operational execution, workflow management, and reporting. |
| `delivery_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for delivery. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `carrier_lowbed_plate` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the carrier lowbed plate attribute. | Required for operational execution, workflow management, and reporting. |
| `driver_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the driver name attribute. | Required for operational execution, workflow management, and reporting. |
| `delivered_spools_count` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (delivered_spools_count). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `total_diameter_inches_delivered` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (total_diameter_inches_delivered). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `delivery_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for delivery. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `fabrication_facility_master.csv`
**Classification:** Master Table | **Columns:** 13

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `facility_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique fabrication yard/shop code. | Primary Key establishing shop capacity, spool fabrication staging, and hydrotesting bays. |
| `facility_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the facility name attribute. | Required for operational execution, workflow management, and reporting. |
| `city` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the city attribute. | Required for operational execution, workflow management, and reporting. |
| `region` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the region attribute. | Required for operational execution, workflow management, and reporting. |
| `location_address` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the location address attribute. | Required for operational execution, workflow management, and reporting. |
| `covered_shop_area_sqm` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the covered shop area sqm attribute. | Required for operational execution, workflow management, and reporting. |
| `open_laydown_yard_sqm` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the open laydown yard sqm attribute. | Required for operational execution, workflow management, and reporting. |
| `monthly_spool_capacity_dia_inch` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the monthly spool capacity dia inch attribute. | Required for operational execution, workflow management, and reporting. |
| `overhead_crane_capacity_tons` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the overhead crane capacity tons attribute. | Required for operational execution, workflow management, and reporting. |
| `certified_welding_bays` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the certified welding bays attribute. | Required for operational execution, workflow management, and reporting. |
| `hydrostatic_test_bays` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the hydrostatic test bays attribute. | Required for operational execution, workflow management, and reporting. |
| `facility_manager` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the facility manager attribute. | Required for operational execution, workflow management, and reporting. |
| `aramco_approved_shop` | `VARCHAR(100)` | `ATTRIBUTE` | NO | Regulatory credential or authority reference: aramco_approved_shop. | Mandatory documentation ensuring strict statutory, oilfield, and environmental compliance. |

---

### Table: `fabrication_job_order_header.csv`
**Classification:** Transaction Table | **Columns:** 16

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `job_order_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction job_order_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `job_order_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the job order number attribute. | Required for operational execution, workflow management, and reporting. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `project_title` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project title attribute. | Required for operational execution, workflow management, and reporting. |
| `application_category` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the application category attribute. | Required for operational execution, workflow management, and reporting. |
| `primary_metallurgy_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the primary metallurgy code attribute. | Required for operational execution, workflow management, and reporting. |
| `qualified_wps_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the qualified wps id attribute. | Required for operational execution, workflow management, and reporting. |
| `fabrication_facility_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the fabrication facility id attribute. | Required for operational execution, workflow management, and reporting. |
| `total_diameter_inches` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (total_diameter_inches). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `contract_value_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): contract_value_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `client_po_contract_ref` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client po contract ref attribute. | Required for operational execution, workflow management, and reporting. |
| `start_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for start. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `target_completion_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for target completion. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `job_order_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for job_order. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `fabrication_sales_invoice.csv`
**Classification:** Transaction Table | **Columns:** 14

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `invoice_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction invoice_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `invoice_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the invoice number attribute. | Required for operational execution, workflow management, and reporting. |
| `invoice_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for invoice. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `job_order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES job_order_header(job_order_id)` | NO | Foreign key referencing master agreement header (job_order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `milestone_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the milestone description attribute. | Required for operational execution, workflow management, and reporting. |
| `diameter_inches_billed` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (diameter_inches_billed). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `subtotal_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `vat_15_percent_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Standard 15% Value Added Tax (VAT) amount in SAR. | Mandatory statutory compliance with ZATCA electronic tax regulations for B2B transactions. |
| `total_invoice_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `client_ses_or_po_reference` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Aramco Service Entry Sheet (SES) approved document reference. | Client-approved proof of delivery; prerequisite for SAP billing and invoice release. |
| `payment_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for payment. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `pipe_spool_tracking_lines.csv`
**Classification:** Transaction Table | **Columns:** 16

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `spool_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction spool_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `job_order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES job_order_header(job_order_id)` | NO | Foreign key referencing master agreement header (job_order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `spool_tag_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the spool tag number attribute. | Required for operational execution, workflow management, and reporting. |
| `isometric_drawing_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the isometric drawing number attribute. | Required for operational execution, workflow management, and reporting. |
| `nominal_pipe_size` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the nominal pipe size attribute. | Required for operational execution, workflow management, and reporting. |
| `schedule_wall_thickness` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the schedule wall thickness attribute. | Required for operational execution, workflow management, and reporting. |
| `material_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the material code attribute. | Required for operational execution, workflow management, and reporting. |
| `total_weld_joints` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the total weld joints attribute. | Required for operational execution, workflow management, and reporting. |
| `spool_diameter_inches` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (spool_diameter_inches). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `cutting_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for cutting. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `fitup_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for fitup. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `welding_completion_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for welding completion. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `assigned_welder_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the assigned welder id attribute. | Required for operational execution, workflow management, and reporting. |
| `ndt_inspection_result` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the ndt inspection result attribute. | Required for operational execution, workflow management, and reporting. |
| `hydrostatic_test_pressure_bar` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the hydrostatic test pressure bar attribute. | Required for operational execution, workflow management, and reporting. |
| `spool_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for spool. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `piping_metallurgy_master.csv`
**Classification:** Master Table | **Columns:** 9

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `material_code` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Standard ASTM/ASME material metallurgy code. | Primary Key defining piping metallurgy classes (Carbon Steel, 316L, Duplex 2205) per Aramco specs. |
| `material_family` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the material family attribute. | Required for operational execution, workflow management, and reporting. |
| `standard_spec` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the standard spec attribute. | Required for operational execution, workflow management, and reporting. |
| `aramco_spec_class` | `VARCHAR(100)` | `ATTRIBUTE` | NO | Regulatory credential or authority reference: aramco_spec_class. | Mandatory documentation ensuring strict statutory, oilfield, and environmental compliance. |
| `flange_spec` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the flange spec attribute. | Required for operational execution, workflow management, and reporting. |
| `fitting_spec` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the fitting spec attribute. | Required for operational execution, workflow management, and reporting. |
| `service_temperature_range` | `DECIMAL(5,2)` | `ATTRIBUTE` | NO | Monitored temperature in degrees Celsius. | Ensures circulation fluid viscosity remains optimal or verifies pharmaceutical cold-chain (2-8C). |
| `corrosion_allowance_mm` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the corrosion allowance mm attribute. | Required for operational execution, workflow management, and reporting. |
| `typical_application` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the typical application attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `piping_product_catalog.csv`
**Classification:** Transaction Table | **Columns:** 18

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `item_sku` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES trading_product_master(item_sku)` | NO | Foreign key referencing product SKU in trading master. | Links order lines and warehouse inventory bins to catalog pricing and specs. |
| `component_category` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the component category attribute. | Required for operational execution, workflow management, and reporting. |
| `brand_manufacturer` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the brand manufacturer attribute. | Required for operational execution, workflow management, and reporting. |
| `item_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item description attribute. | Required for operational execution, workflow management, and reporting. |
| `part_model_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the part model number attribute. | Required for operational execution, workflow management, and reporting. |
| `material_grade` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the material grade attribute. | Required for operational execution, workflow management, and reporting. |
| `nominal_pipe_size` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the nominal pipe size attribute. | Required for operational execution, workflow management, and reporting. |
| `pressure_rating_schedule` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the pressure rating schedule attribute. | Required for operational execution, workflow management, and reporting. |
| `end_connection_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the end connection type attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_cost_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): unit_cost_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `unit_selling_price_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `quantity_on_hand` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Total physical units currently located inside warehouse/depot bins. | Reflects audited physical stock residing on shelves, racks, and laydown yards. |
| `quantity_allocated` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Stock committed to active sales orders or ongoing project mobilizations. | Locks inventory to prevent double-booking while awaiting staging and dispatch. |
| `quantity_available` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Net unreserved stock immediately free for quotation or assignment. | Primary operational metric: `quantity_available = quantity_on_hand - quantity_allocated`. |
| `quantity_sold_ytd` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Cumulative quantity sold or consumed year-to-date in current fiscal year. | Informs supply chain replenishment velocity, annual demand forecasting, and turnover ratios. |
| `total_sales_value_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `reorder_level_qty` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Minimum stock threshold triggering automated purchase replenishment. | Guarantees continuous stock availability accounting for international supplier lead times. |
| `stock_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for stock. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `spool_qa_inspection_log.csv`
**Classification:** Transaction Table | **Columns:** 9

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `inspection_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inspection id attribute. | Required for operational execution, workflow management, and reporting. |
| `spool_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction spool_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `job_order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES job_order_header(job_order_id)` | NO | Foreign key referencing master agreement header (job_order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `inspection_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inspection type attribute. | Required for operational execution, workflow management, and reporting. |
| `applicable_code_standard` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the applicable code standard attribute. | Required for operational execution, workflow management, and reporting. |
| `inspector_certification_badge` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inspector certification badge attribute. | Required for operational execution, workflow management, and reporting. |
| `test_result` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the test result attribute. | Required for operational execution, workflow management, and reporting. |
| `clearance_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for clearance. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `client_tpi_signoff` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client tpi signoff attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `welding_procedure_wps_master.csv`
**Classification:** Master Table | **Columns:** 11

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `wps_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the wps id attribute. | Required for operational execution, workflow management, and reporting. |
| `procedure_title` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the procedure title attribute. | Required for operational execution, workflow management, and reporting. |
| `welding_process` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the welding process attribute. | Required for operational execution, workflow management, and reporting. |
| `base_material_p_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the base material p number attribute. | Required for operational execution, workflow management, and reporting. |
| `filler_metal_aws_class` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the filler metal aws class attribute. | Required for operational execution, workflow management, and reporting. |
| `thickness_range_qualified_mm` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the thickness range qualified mm attribute. | Required for operational execution, workflow management, and reporting. |
| `diameter_range_qualified_inch` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (diameter_range_qualified_inch). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `preheat_temperature_c` | `DECIMAL(5,2)` | `ATTRIBUTE` | NO | Monitored temperature in degrees Celsius. | Ensures circulation fluid viscosity remains optimal or verifies pharmaceutical cold-chain (2-8C). |
| `pwht_required` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the pwht required attribute. | Required for operational execution, workflow management, and reporting. |
| `aramco_approval_code` | `VARCHAR(100)` | `ATTRIBUTE` | NO | Regulatory credential or authority reference: aramco_approval_code. | Mandatory documentation ensuring strict statutory, oilfield, and environmental compliance. |
| `qualified_standard` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the qualified standard attribute. | Required for operational execution, workflow management, and reporting. |

---

