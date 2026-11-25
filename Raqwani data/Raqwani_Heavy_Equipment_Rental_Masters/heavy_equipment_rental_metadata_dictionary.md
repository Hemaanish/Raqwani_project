# Yahya Ahmed Raqwani Co. Ltd. - Division 1: Heavy Equipment Rental
## Data Dictionary & Column Metadata

This document provides the complete schema metadata, technical data types, key constraints, functional descriptions, and business justifications for every table and column in **Heavy Equipment Rental**.

---

### Table: `client_master.csv`
**Classification:** Master Table | **Columns:** 12

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `client_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique identifier for corporate clients across the enterprise. | Primary Key enabling multi-divisional relationship mapping, CRM continuity, and unified credit limit control. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `arabic_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the arabic name attribute. | Required for operational execution, workflow management, and reporting. |
| `client_category` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client category attribute. | Required for operational execution, workflow management, and reporting. |
| `cr_number` | `VARCHAR(20)` | `ATTRIBUTE` | NO | Ministry of Commerce Commercial Registration (CR) number. | Validates corporate legal status and commercial license to execute industrial contracts in KSA. |
| `vat_registration_number` | `VARCHAR(15)` | `ATTRIBUTE` | NO | Official 15-digit Tax Identification Number (TIN) registered with ZATCA. | Statutory requirement under Saudi tax law; mandatory on all tax invoices. |
| `aramco_vendor_id` | `VARCHAR(20)` | `ATTRIBUTE` | NO | Saudi Aramco SAP Vendor Code (e.g. 100xxxxx). | Mandatory identifier for contract awards, e-marketplace bidding, and SAP SES processing. |
| `headquarters_city` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the headquarters city attribute. | Required for operational execution, workflow management, and reporting. |
| `country` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (country). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `payment_terms` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the payment terms attribute. | Required for operational execution, workflow management, and reporting. |
| `credit_limit_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): credit_limit_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `is_active` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the is active attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `client_master_no_arabic.csv`
**Classification:** Master Table | **Columns:** 11

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `client_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique identifier for corporate clients across the enterprise. | Primary Key enabling multi-divisional relationship mapping, CRM continuity, and unified credit limit control. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `client_category` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client category attribute. | Required for operational execution, workflow management, and reporting. |
| `cr_number` | `VARCHAR(20)` | `ATTRIBUTE` | NO | Ministry of Commerce Commercial Registration (CR) number. | Validates corporate legal status and commercial license to execute industrial contracts in KSA. |
| `vat_registration_number` | `VARCHAR(15)` | `ATTRIBUTE` | NO | Official 15-digit Tax Identification Number (TIN) registered with ZATCA. | Statutory requirement under Saudi tax law; mandatory on all tax invoices. |
| `aramco_vendor_id` | `VARCHAR(20)` | `ATTRIBUTE` | NO | Saudi Aramco SAP Vendor Code (e.g. 100xxxxx). | Mandatory identifier for contract awards, e-marketplace bidding, and SAP SES processing. |
| `headquarters_city` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the headquarters city attribute. | Required for operational execution, workflow management, and reporting. |
| `country` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (country). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `payment_terms` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the payment terms attribute. | Required for operational execution, workflow management, and reporting. |
| `credit_limit_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): credit_limit_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `is_active` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the is active attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `daily_equipment_timesheet.csv`
**Classification:** Transaction Table | **Columns:** 14

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `timesheet_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction timesheet_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `timesheet_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for timesheet. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `contract_line_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique surrogate primary key for this transaction line item. | Enables granular line-level pricing, batch allocation, and individual status tracking. |
| `equipment_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES equipment_fleet_master(equipment_id)` | NO | Foreign key referencing serialized machinery unit. | Associates timesheets, maintenance downtime, and billing directly to physical assets. |
| `operator_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES equipment_operator_master(operator_id)` | NO | Foreign key referencing certified equipment operator. | Tracks operator safety badges, Aramco certification validity, and shift hours. |
| `start_hour_meter` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (start_hour_meter). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `end_hour_meter` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (end_hour_meter). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `regular_operating_hours` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (regular_operating_hours). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `overtime_hours` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (overtime_hours). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `standby_hours` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (standby_hours). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `breakdown_downtime_hours` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (breakdown_downtime_hours). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `client_work_permit_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client work permit number attribute. | Required for operational execution, workflow management, and reporting. |
| `client_supervisor_sign_off` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client supervisor sign off attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `equipment_category_master.csv`
**Classification:** Master Table | **Columns:** 8

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `category_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique category/dimension taxonomy code. | Primary Key classifying products, equipment, and services into structured domains. |
| `category_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the category name attribute. | Required for operational execution, workflow management, and reporting. |
| `tagline` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the tagline attribute. | Required for operational execution, workflow management, and reporting. |
| `description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the description attribute. | Required for operational execution, workflow management, and reporting. |
| `capacity_range` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the capacity range attribute. | Required for operational execution, workflow management, and reporting. |
| `supported_brands` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the supported brands attribute. | Required for operational execution, workflow management, and reporting. |
| `operator_certification_required` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the operator certification required attribute. | Required for operational execution, workflow management, and reporting. |
| `has_subtypes` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the has subtypes attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `equipment_fleet_master.csv`
**Classification:** Master Table | **Columns:** 20

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `equipment_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES equipment_fleet_master(equipment_id)` | NO | Foreign key referencing serialized machinery unit. | Associates timesheets, maintenance downtime, and billing directly to physical assets. |
| `equipment_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the equipment name attribute. | Required for operational execution, workflow management, and reporting. |
| `category_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES category_master(category_id)` | NO | Foreign key referencing parent category. | Enables hierarchical taxonomy roll-ups and reporting categorization. |
| `type_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the type id attribute. | Required for operational execution, workflow management, and reporting. |
| `brand_make` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the brand make attribute. | Required for operational execution, workflow management, and reporting. |
| `model_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the model number attribute. | Required for operational execution, workflow management, and reporting. |
| `capacity_value` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the capacity value attribute. | Required for operational execution, workflow management, and reporting. |
| `capacity_unit` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the capacity unit attribute. | Required for operational execution, workflow management, and reporting. |
| `year_of_manufacture` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the year of manufacture attribute. | Required for operational execution, workflow management, and reporting. |
| `ownership_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for ownership. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |
| `chassis_vin_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the chassis vin number attribute. | Required for operational execution, workflow management, and reporting. |
| `plate_asset_tag` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the plate asset tag attribute. | Required for operational execution, workflow management, and reporting. |
| `aramco_sticker_no` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Aramco Plant Inspection Certification sticker reference. | Required safety credential; uncertified machinery cannot enter Aramco facilities. |
| `aramco_sticker_expiry` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Aramco Plant Inspection Certification sticker reference. | Required safety credential; uncertified machinery cannot enter Aramco facilities. |
| `third_party_cert_expiry` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the third party cert expiry attribute. | Required for operational execution, workflow management, and reporting. |
| `base_hourly_rate_sar` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (base_hourly_rate_sar). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `base_daily_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `base_monthly_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `current_yard_location_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES yard_location_master(yard_id)` | NO | Foreign key referencing company logistics yard. | Tracks equipment yard staging, preventative servicing base, and dispatch logistics. |
| `availability_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for availability. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `equipment_maintenance_log.csv`
**Classification:** Transaction Table | **Columns:** 13

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `maintenance_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction maintenance_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `equipment_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES equipment_fleet_master(equipment_id)` | NO | Foreign key referencing serialized machinery unit. | Associates timesheets, maintenance downtime, and billing directly to physical assets. |
| `equipment_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the equipment name attribute. | Required for operational execution, workflow management, and reporting. |
| `service_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for service. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `maintenance_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the maintenance type attribute. | Required for operational execution, workflow management, and reporting. |
| `servicing_yard_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES yard_location_master(yard_id)` | NO | Foreign key referencing company logistics yard. | Tracks equipment yard staging, preventative servicing base, and dispatch logistics. |
| `hour_meter_at_service` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (hour_meter_at_service). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `work_performed_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the work performed description attribute. | Required for operational execution, workflow management, and reporting. |
| `parts_cost_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): parts_cost_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `labor_cost_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): labor_cost_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `total_cost_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `downtime_days` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (downtime_days). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `maintenance_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for maintenance. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `equipment_operator_master.csv`
**Classification:** Master Table | **Columns:** 10

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `operator_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique employee badge/record identifier for heavy equipment operators. | Mandatory Primary Key tracking certified personnel, Aramco safety badges, and shift allocation. |
| `full_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the full name attribute. | Required for operational execution, workflow management, and reporting. |
| `nationality` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the nationality attribute. | Required for operational execution, workflow management, and reporting. |
| `national_iqama_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the national iqama id attribute. | Required for operational execution, workflow management, and reporting. |
| `trade_role` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the trade role attribute. | Required for operational execution, workflow management, and reporting. |
| `aramco_cert_badge_no` | `VARCHAR(100)` | `ATTRIBUTE` | NO | Regulatory credential or authority reference: aramco_cert_badge_no. | Mandatory documentation ensuring strict statutory, oilfield, and environmental compliance. |
| `aramco_cert_level` | `VARCHAR(100)` | `ATTRIBUTE` | NO | Regulatory credential or authority reference: aramco_cert_level. | Mandatory documentation ensuring strict statutory, oilfield, and environmental compliance. |
| `cert_expiry_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for cert expiry. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `assigned_yard_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the assigned yard id attribute. | Required for operational execution, workflow management, and reporting. |
| `status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for status. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `equipment_type_master.csv`
**Classification:** Master Table | **Columns:** 5

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `type_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Specific equipment sub-type identifier. | Primary Key structuring sub-categories (e.g. All Terrain vs Rough Terrain Cranes). |
| `category_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES category_master(category_id)` | NO | Foreign key referencing parent category. | Enables hierarchical taxonomy roll-ups and reporting categorization. |
| `type_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the type name attribute. | Required for operational execution, workflow management, and reporting. |
| `type_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the type code attribute. | Required for operational execution, workflow management, and reporting. |
| `typical_applications` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the typical applications attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `project_site_master.csv`
**Classification:** Master Table | **Columns:** 11

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `project_site_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique project site identifier across the Kingdom. | Primary Key anchoring site deployments, client mega-projects (Aramco, NEOM), and regional logistics. |
| `project_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project name attribute. | Required for operational execution, workflow management, and reporting. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `epc_contractor_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the epc contractor id attribute. | Required for operational execution, workflow management, and reporting. |
| `site_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the site type attribute. | Required for operational execution, workflow management, and reporting. |
| `region` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the region attribute. | Required for operational execution, workflow management, and reporting. |
| `nearest_city` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the nearest city attribute. | Required for operational execution, workflow management, and reporting. |
| `gps_coordinates` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the gps coordinates attribute. | Required for operational execution, workflow management, and reporting. |
| `operating_yard_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES yard_location_master(yard_id)` | NO | Foreign key referencing company logistics yard. | Tracks equipment yard staging, preventative servicing base, and dispatch logistics. |
| `project_lead_manager` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the project lead manager attribute. | Required for operational execution, workflow management, and reporting. |
| `status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for status. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `rental_billing_invoice.csv`
**Classification:** Transaction Table | **Columns:** 15

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `invoice_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction invoice_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `invoice_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the invoice number attribute. | Required for operational execution, workflow management, and reporting. |
| `invoice_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for invoice. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `billing_month` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the billing month attribute. | Required for operational execution, workflow management, and reporting. |
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `base_rental_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): base_rental_amount_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `overtime_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): overtime_amount_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `mobilization_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): mobilization_amount_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `subtotal_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `vat_15_percent_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Standard 15% Value Added Tax (VAT) amount in SAR. | Mandatory statutory compliance with ZATCA electronic tax regulations for B2B transactions. |
| `total_invoice_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `client_ses_or_po_number` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Aramco Service Entry Sheet (SES) approved document reference. | Client-approved proof of delivery; prerequisite for SAP billing and invoice release. |
| `payment_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for payment. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `rental_contract_header.csv`
**Classification:** Transaction Table | **Columns:** 9

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `contract_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contract number attribute. | Required for operational execution, workflow management, and reporting. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `contract_start_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for contract start. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `contract_end_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for contract end. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `billing_cycle` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the billing cycle attribute. | Required for operational execution, workflow management, and reporting. |
| `payment_terms` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the payment terms attribute. | Required for operational execution, workflow management, and reporting. |
| `contract_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for contract. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `rental_contract_lines.csv`
**Classification:** Transaction Table | **Columns:** 11

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `contract_line_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique surrogate primary key for this transaction line item. | Enables granular line-level pricing, batch allocation, and individual status tracking. |
| `contract_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES contract_header(contract_id)` | NO | Foreign key referencing master agreement header (contract_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `equipment_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES equipment_fleet_master(equipment_id)` | NO | Foreign key referencing serialized machinery unit. | Associates timesheets, maintenance downtime, and billing directly to physical assets. |
| `assigned_operator_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES equipment_operator_master(operator_id)` | NO | Foreign key referencing certified equipment operator. | Tracks operator safety badges, Aramco certification validity, and shift hours. |
| `rate_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the rate type attribute. | Required for operational execution, workflow management, and reporting. |
| `agreed_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `overtime_hourly_rate_sar` | `DECIMAL(10,2)` | `ATTRIBUTE` | NO | Operating hour reading or meter metric (overtime_hourly_rate_sar). | Crucial for timesheet revenue calculation, operator overtime payroll, and equipment maintenance intervals. |
| `mobilization_charge_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): mobilization_charge_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `demobilization_charge_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): demobilization_charge_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `mobilization_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for mobilization. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `line_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for line. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `yard_location_master.csv`
**Classification:** Master Table | **Columns:** 9

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `yard_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique depot location code for company equipment yards. | Primary Key establishing operating base, asset staging, and regional logistics control. |
| `yard_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the yard name attribute. | Required for operational execution, workflow management, and reporting. |
| `city` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the city attribute. | Required for operational execution, workflow management, and reporting. |
| `region` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the region attribute. | Required for operational execution, workflow management, and reporting. |
| `location_address` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the location address attribute. | Required for operational execution, workflow management, and reporting. |
| `yard_type` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the yard type attribute. | Required for operational execution, workflow management, and reporting. |
| `capacity_sqm` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the capacity sqm attribute. | Required for operational execution, workflow management, and reporting. |
| `manager_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the manager name attribute. | Required for operational execution, workflow management, and reporting. |
| `contact_phone` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contact phone attribute. | Required for operational execution, workflow management, and reporting. |

---

