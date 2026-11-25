# Yahya Ahmed Raqwani Co. Ltd. (Raqwani Company)
## Enterprise OLTP Relational Data Dictionary

**Company Profile:** Founded in 2007 | Al-Khobar, Saudi Arabia | ~$17.1M USD Annual Turnover
**Architecture:** Relational OLTP Database Schema across 6 Operating Divisions | 63 Relational Tables | 714 Data Columns
**Regulatory & Standards Compliance:** Saudi Aramco SAPMT & Engineering Standards (SAES/SAMSS), ZATCA Phase-2 Tax Law (15% VAT), Saudi Red Crescent Authority (SRCA), SFDA Medical Device Regulations, HCIS Security Directives, ISO 9001:2015, ISO 45001:2018, ASME B31.3 / IX, and NAS 1638 / ISO 4406.

---

# Division 1: Heavy Equipment Rental

### Table: `client_master.csv`
**Classification:** Master Table | **Total Columns:** 12

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 11

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 14

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 8

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 20

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 13

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 10

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 5

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `type_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Specific equipment sub-type identifier. | Primary Key structuring sub-categories (e.g. All Terrain vs Rough Terrain Cranes). |
| `category_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES category_master(category_id)` | NO | Foreign key referencing parent category. | Enables hierarchical taxonomy roll-ups and reporting categorization. |
| `type_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the type name attribute. | Required for operational execution, workflow management, and reporting. |
| `type_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the type code attribute. | Required for operational execution, workflow management, and reporting. |
| `typical_applications` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the typical applications attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `project_site_master.csv`
**Classification:** Master Table | **Total Columns:** 11

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 15

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 9

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 11

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 9

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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

# Division 2: Industrial Trading

### Table: `trading_category_master.csv`
**Classification:** Master Table | **Total Columns:** 5

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `category_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique category/dimension taxonomy code. | Primary Key classifying products, equipment, and services into structured domains. |
| `category_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the category name attribute. | Required for operational execution, workflow management, and reporting. |
| `tagline` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the tagline attribute. | Required for operational execution, workflow management, and reporting. |
| `description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the description attribute. | Required for operational execution, workflow management, and reporting. |
| `target_industry` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the target industry attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `trading_delivery_note.csv`
**Classification:** Transaction Table | **Total Columns:** 11

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `delivery_note_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction delivery_note_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `delivery_note_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the delivery note number attribute. | Required for operational execution, workflow management, and reporting. |
| `order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES order_header(order_id)` | NO | Foreign key referencing master agreement header (order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `destination_project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `dispatch_warehouse_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES warehouse_master(warehouse_id)` | NO | Foreign key referencing physical warehouse depot. | Identifies stocking location, dispatch point, and regional inventory custody. |
| `delivery_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for delivery. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `transport_vehicle_plate` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the transport vehicle plate attribute. | Required for operational execution, workflow management, and reporting. |
| `driver_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the driver name attribute. | Required for operational execution, workflow management, and reporting. |
| `received_by_representative` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the received by representative attribute. | Required for operational execution, workflow management, and reporting. |
| `delivery_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for delivery. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_inventory_by_warehouse.csv`
**Classification:** Master Table | **Total Columns:** 8

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `inventory_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inventory id attribute. | Required for operational execution, workflow management, and reporting. |
| `warehouse_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES warehouse_master(warehouse_id)` | NO | Foreign key referencing physical warehouse depot. | Identifies stocking location, dispatch point, and regional inventory custody. |
| `item_sku` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES trading_product_master(item_sku)` | NO | Foreign key referencing product SKU in trading master. | Links order lines and warehouse inventory bins to catalog pricing and specs. |
| `bin_rack_location` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the bin rack location attribute. | Required for operational execution, workflow management, and reporting. |
| `quantity_on_hand` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Total physical units currently located inside warehouse/depot bins. | Reflects audited physical stock residing on shelves, racks, and laydown yards. |
| `quantity_allocated` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Stock committed to active sales orders or ongoing project mobilizations. | Locks inventory to prevent double-booking while awaiting staging and dispatch. |
| `quantity_available` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Net unreserved stock immediately free for quotation or assignment. | Primary operational metric: `quantity_available = quantity_on_hand - quantity_allocated`. |
| `last_stock_count_date` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (last_stock_count_date). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |

---

### Table: `trading_product_master.csv`
**Classification:** Master Table | **Total Columns:** 17

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `item_sku` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique Stock Keeping Unit (SKU) identifier. | Primary Key ensuring exact tracking across procurement, stock balances, and sales orders. |
| `category_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES category_master(category_id)` | NO | Foreign key referencing parent category. | Enables hierarchical taxonomy roll-ups and reporting categorization. |
| `preferred_supplier_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the preferred supplier id attribute. | Required for operational execution, workflow management, and reporting. |
| `item_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item name attribute. | Required for operational execution, workflow management, and reporting. |
| `brand_make` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the brand make attribute. | Required for operational execution, workflow management, and reporting. |
| `model_part_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the model part number attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_of_measure` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the unit of measure attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_cost_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): unit_cost_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `unit_selling_price_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `quantity_on_hand` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Total physical units currently located inside warehouse/depot bins. | Reflects audited physical stock residing on shelves, racks, and laydown yards. |
| `quantity_allocated` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Stock committed to active sales orders or ongoing project mobilizations. | Locks inventory to prevent double-booking while awaiting staging and dispatch. |
| `quantity_available` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Net unreserved stock immediately free for quotation or assignment. | Primary operational metric: `quantity_available = quantity_on_hand - quantity_allocated`. |
| `quantity_sold_ytd` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Cumulative quantity sold or consumed year-to-date in current fiscal year. | Informs supply chain replenishment velocity, annual demand forecasting, and turnover ratios. |
| `total_sales_value_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `reorder_level_qty` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Minimum stock threshold triggering automated purchase replenishment. | Guarantees continuous stock availability accounting for international supplier lead times. |
| `safety_stock_qty` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (safety_stock_qty). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `stock_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for stock. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_purchase_order_header.csv`
**Classification:** Transaction Table | **Total Columns:** 9

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `po_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES po_header(po_id)` | NO | Foreign key referencing master agreement header (po_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `po_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the po number attribute. | Required for operational execution, workflow management, and reporting. |
| `supplier_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the supplier id attribute. | Required for operational execution, workflow management, and reporting. |
| `supplier_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the supplier name attribute. | Required for operational execution, workflow management, and reporting. |
| `target_warehouse_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES warehouse_master(warehouse_id)` | NO | Foreign key referencing physical warehouse depot. | Identifies stocking location, dispatch point, and regional inventory custody. |
| `po_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for po. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `delivery_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for delivery. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `po_total_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `po_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for po. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_purchase_order_lines.csv`
**Classification:** Transaction Table | **Total Columns:** 8

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `po_line_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique surrogate primary key for this transaction line item. | Enables granular line-level pricing, batch allocation, and individual status tracking. |
| `po_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES po_header(po_id)` | NO | Foreign key referencing master agreement header (po_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `item_sku` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES trading_product_master(item_sku)` | NO | Foreign key referencing product SKU in trading master. | Links order lines and warehouse inventory bins to catalog pricing and specs. |
| `item_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item name attribute. | Required for operational execution, workflow management, and reporting. |
| `ordered_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (ordered_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `received_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (received_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `unit_cost_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): unit_cost_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `line_total_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |

---

### Table: `trading_sales_invoice.csv`
**Classification:** Transaction Table | **Total Columns:** 12

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `invoice_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction invoice_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `invoice_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the invoice number attribute. | Required for operational execution, workflow management, and reporting. |
| `invoice_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for invoice. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES order_header(order_id)` | NO | Foreign key referencing master agreement header (order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `subtotal_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `vat_15_percent_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Standard 15% Value Added Tax (VAT) amount in SAR. | Mandatory statutory compliance with ZATCA electronic tax regulations for B2B transactions. |
| `total_invoice_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `client_po_or_ses_number` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Aramco Service Entry Sheet (SES) approved document reference. | Client-approved proof of delivery; prerequisite for SAP billing and invoice release. |
| `payment_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for payment. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_sales_order_header.csv`
**Classification:** Transaction Table | **Total Columns:** 12

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `order_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction order_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `order_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the order number attribute. | Required for operational execution, workflow management, and reporting. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `order_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for order. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `delivery_due_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for delivery due. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `client_po_reference` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client po reference attribute. | Required for operational execution, workflow management, and reporting. |
| `order_subtotal_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `vat_15_percent_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Standard 15% Value Added Tax (VAT) amount in SAR. | Mandatory statutory compliance with ZATCA electronic tax regulations for B2B transactions. |
| `order_total_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `order_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for order. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_sales_order_lines.csv`
**Classification:** Transaction Table | **Total Columns:** 9

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `order_line_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique surrogate primary key for this transaction line item. | Enables granular line-level pricing, batch allocation, and individual status tracking. |
| `order_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction order_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `item_sku` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES trading_product_master(item_sku)` | NO | Foreign key referencing product SKU in trading master. | Links order lines and warehouse inventory bins to catalog pricing and specs. |
| `item_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item name attribute. | Required for operational execution, workflow management, and reporting. |
| `ordered_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (ordered_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `shipped_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (shipped_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `unit_selling_price_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `line_subtotal_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `line_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for line. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_supplier_master.csv`
**Classification:** Master Table | **Total Columns:** 8

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `supplier_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique vendor code for industrial OEM manufacturers and distributors. | Primary Key managing procurement terms, purchase orders, and supplier scorecards. |
| `supplier_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the supplier name attribute. | Required for operational execution, workflow management, and reporting. |
| `brand_names` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the brand names attribute. | Required for operational execution, workflow management, and reporting. |
| `country_of_origin` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (country_of_origin). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `supplier_category` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the supplier category attribute. | Required for operational execution, workflow management, and reporting. |
| `payment_terms` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the payment terms attribute. | Required for operational execution, workflow management, and reporting. |
| `currency` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the currency attribute. | Required for operational execution, workflow management, and reporting. |
| `contact_email` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contact email attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `trading_warehouse_master.csv`
**Classification:** Master Table | **Total Columns:** 8

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `warehouse_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique facility code for central distribution warehouses. | Primary Key enabling bin/rack inventory allocation, transfer orders, and multi-facility logistics. |
| `warehouse_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the warehouse name attribute. | Required for operational execution, workflow management, and reporting. |
| `city` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the city attribute. | Required for operational execution, workflow management, and reporting. |
| `region` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the region attribute. | Required for operational execution, workflow management, and reporting. |
| `location_address` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the location address attribute. | Required for operational execution, workflow management, and reporting. |
| `storage_capacity_sqft` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the storage capacity sqft attribute. | Required for operational execution, workflow management, and reporting. |
| `warehouse_manager` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the warehouse manager attribute. | Required for operational execution, workflow management, and reporting. |
| `contact_phone` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contact phone attribute. | Required for operational execution, workflow management, and reporting. |

---

# Division 3: Piping and Fabrication

### Table: `fabrication_category_master.csv`
**Classification:** Master Table | **Total Columns:** 5

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `dimension_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique category/dimension taxonomy code. | Primary Key classifying products, equipment, and services into structured domains. |
| `dimension_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the dimension name attribute. | Required for operational execution, workflow management, and reporting. |
| `tagline` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the tagline attribute. | Required for operational execution, workflow management, and reporting. |
| `description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the description attribute. | Required for operational execution, workflow management, and reporting. |
| `key_elements` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the key elements attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `fabrication_delivery_note.csv`
**Classification:** Transaction Table | **Total Columns:** 12

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 13

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 16

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 14

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 16

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 9

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 18

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 9

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 11

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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

# Division 4: Healthcare and Medical Supplies

### Table: `medical_ambulance_clinic_fleet.csv`
**Classification:** Master Table | **Total Columns:** 12

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 11

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 12

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 5

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `category_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique category/dimension taxonomy code. | Primary Key classifying products, equipment, and services into structured domains. |
| `category_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the category name attribute. | Required for operational execution, workflow management, and reporting. |
| `category_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the category description attribute. | Required for operational execution, workflow management, and reporting. |
| `sfda_classification` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Food and Drug Authority (SFDA) Medical Device Authorization code. | Mandatory legal clearance for marketing, distributing, and operating medical equipment in KSA. |
| `typical_clients` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the typical clients attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `medical_contract_header.csv`
**Classification:** Transaction Table | **Total Columns:** 12

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 13

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 11

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 17

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 13

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 8

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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

# Division 5: Ecotech Shutdown and Industrial Services

### Table: `ecotech_chemical_and_pigging_catalog.csv`
**Classification:** Transaction Table | **Total Columns:** 14

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 6

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `standard_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the standard code attribute. | Required for operational execution, workflow management, and reporting. |
| `standard_family` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the standard family attribute. | Required for operational execution, workflow management, and reporting. |
| `cleanliness_level` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the cleanliness level attribute. | Required for operational execution, workflow management, and reporting. |
| `particle_count_range_per_100ml` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (particle_count_range_per_100ml). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `equivalent_iso_4406` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the equivalent iso 4406 attribute. | Required for operational execution, workflow management, and reporting. |
| `application_domain` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the application domain attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `ecotech_equipment_mobilization_note.csv`
**Classification:** Master Table | **Total Columns:** 14

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 15

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 14

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 6

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `discipline_code` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Standard industrial service discipline code. | Primary Key organizing engineering capabilities (N2 leak testing, HVOF, chemical cleaning). |
| `discipline_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the discipline name attribute. | Required for operational execution, workflow management, and reporting. |
| `service_category` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the service category attribute. | Required for operational execution, workflow management, and reporting. |
| `governing_standard` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the governing standard attribute. | Required for operational execution, workflow management, and reporting. |
| `execution_methodology` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the execution methodology attribute. | Required for operational execution, workflow management, and reporting. |
| `typical_applications` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the typical applications attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `ecotech_service_execution_job_lines.csv`
**Classification:** Transaction Table | **Total Columns:** 13

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 12

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 7

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 15

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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

# Division 6: Metro Construction and Maintenance

### Table: `metro_boq_bill_of_quantities_master.csv`
**Classification:** Master Table | **Total Columns:** 6

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `boq_code` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Standardized Bill of Quantities trade item code. | Primary Key defining contractual work scopes, standard unit rates, and progress measurement. |
| `trade_code` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the trade code attribute. | Required for operational execution, workflow management, and reporting. |
| `item_description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item description attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_of_measure` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the unit of measure attribute. | Required for operational execution, workflow management, and reporting. |
| `standard_unit_rate_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `engineering_spec_reference` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the engineering spec reference attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `metro_construction_material_catalog.csv`
**Classification:** Transaction Table | **Total Columns:** 13

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 8

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 15

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 14

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 14

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 11

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Transaction Table | **Total Columns:** 10

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 10

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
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
**Classification:** Master Table | **Total Columns:** 5

| Column Name | Data Type | Key Constraint | Nullable | Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `trade_code` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Standard construction trade code. | Primary Key structuring civil, steel, MEP, and security fencing scopes of work. |
| `trade_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the trade name attribute. | Required for operational execution, workflow management, and reporting. |
| `division_sector` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the division sector attribute. | Required for operational execution, workflow management, and reporting. |
| `governing_standard` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the governing standard attribute. | Required for operational execution, workflow management, and reporting. |
| `description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the description attribute. | Required for operational execution, workflow management, and reporting. |

---

