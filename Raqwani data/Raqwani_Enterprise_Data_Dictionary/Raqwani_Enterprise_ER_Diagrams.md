# Yahya Ahmed Raqwani Co. Ltd. (Raqwani Company)
## Enterprise Entity-Relationship (ER) Architecture

This document contains the official **Entity-Relationship (ER) Diagrams** for all 6 operating divisions of Yahya Ahmed Raqwani Co. Ltd., visualizing table relationships, cardinalities (`||--o{`, `||--||`, `}|--||`), primary keys (`PK`), and foreign keys (`FK`).

---

# Enterprise Master Architecture: Cross-Divisional Integration
The diagram below illustrates how **`CLIENT_MASTER`** and **`PROJECT_SITE_MASTER`** act as the central operational backbone, connecting all 6 business divisions into a unified corporate ERP/OLTP ecosystem.

```mermaid
erDiagram
    CLIENT_MASTER ||--o{ RENTAL_CONTRACT_HEADER : "Div1_Heavy_Equipment"
    CLIENT_MASTER ||--o{ TRADING_SALES_ORDER_HEADER : "Div2_Industrial_Trading"
    CLIENT_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "Div3_Piping_Fabrication"
    CLIENT_MASTER ||--o{ MEDICAL_CONTRACT_HEADER : "Div4_Raqwani_Medicals"
    CLIENT_MASTER ||--o{ ECOTECH_WORK_ORDER_HEADER : "Div5_Ecotech_Shutdown"
    CLIENT_MASTER ||--o{ METRO_PRIME_CONTRACT_HEADER : "Div6_Metro_Construction"

    PROJECT_SITE_MASTER ||--o{ RENTAL_CONTRACT_HEADER : "Div1_Site_Deploy"
    PROJECT_SITE_MASTER ||--o{ TRADING_SALES_ORDER_HEADER : "Div2_Site_Delivery"
    PROJECT_SITE_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "Div3_Site_Erection"
    PROJECT_SITE_MASTER ||--o{ MEDICAL_CONTRACT_HEADER : "Div4_Site_Clinics"
    PROJECT_SITE_MASTER ||--o{ ECOTECH_WORK_ORDER_HEADER : "Div5_Site_Outages"
    PROJECT_SITE_MASTER ||--o{ METRO_PRIME_CONTRACT_HEADER : "Div6_Site_Contracting"

    CLIENT_MASTER {
        string client_id PK
        string client_name
        string cr_number
        string vat_registration_number
        string aramco_vendor_id
        decimal credit_limit_sar
    }

    PROJECT_SITE_MASTER {
        string project_site_id PK
        string client_id FK
        string project_name
        string site_type
        string region
    }

    RENTAL_CONTRACT_HEADER {
        string contract_id PK
        string client_id FK
        string project_site_id FK
        string contract_number
    }

    TRADING_SALES_ORDER_HEADER {
        string order_id PK
        string client_id FK
        string project_site_id FK
        string order_number
    }

    FABRICATION_JOB_ORDER_HEADER {
        string job_order_id PK
        string client_id FK
        string project_site_id FK
        string job_order_number
    }

    MEDICAL_CONTRACT_HEADER {
        string contract_id PK
        string client_id FK
        string assigned_project_site_id FK
        string contract_number
    }

    ECOTECH_WORK_ORDER_HEADER {
        string work_order_id PK
        string client_id FK
        string assigned_project_site_id FK
        string work_order_number
    }

    METRO_PRIME_CONTRACT_HEADER {
        string contract_id PK
        string client_id FK
        string assigned_project_site_id FK
        string contract_number
    }

```

---

# Division 1: Heavy Equipment Rental ER Diagram
Visualizes the relationship between yard depots, categories, 176 fleet units, 50 certified operators, rental contracts, daily shift timesheets, maintenance logs, and monthly invoices.

```mermaid
erDiagram
    CLIENT_MASTER ||--o{ PROJECT_SITE_MASTER : "commissions"
    CLIENT_MASTER ||--o{ RENTAL_CONTRACT_HEADER : "signs"
    CLIENT_MASTER ||--o{ RENTAL_BILLING_INVOICE : "billed_to"
    
    YARD_LOCATION_MASTER ||--o{ EQUIPMENT_FLEET_MASTER : "stations"
    YARD_LOCATION_MASTER ||--o{ EQUIPMENT_OPERATOR_MASTER : "bases"
    YARD_LOCATION_MASTER ||--o{ PROJECT_SITE_MASTER : "supports"
    YARD_LOCATION_MASTER ||--o{ EQUIPMENT_MAINTENANCE_LOG : "services_at"
    
    EQUIPMENT_CATEGORY_MASTER ||--o{ EQUIPMENT_TYPE_MASTER : "subdivides"
    EQUIPMENT_CATEGORY_MASTER ||--o{ EQUIPMENT_FLEET_MASTER : "categorizes"
    EQUIPMENT_TYPE_MASTER ||--o{ EQUIPMENT_FLEET_MASTER : "specifies"
    
    PROJECT_SITE_MASTER ||--o{ RENTAL_CONTRACT_HEADER : "hosts"
    PROJECT_SITE_MASTER ||--o{ RENTAL_BILLING_INVOICE : "site_location"
    
    RENTAL_CONTRACT_HEADER ||--|{ RENTAL_CONTRACT_LINES : "contains"
    RENTAL_CONTRACT_HEADER ||--o{ DAILY_EQUIPMENT_TIMESHEET : "records_shifts"
    RENTAL_CONTRACT_HEADER ||--o{ RENTAL_BILLING_INVOICE : "generates"
    
    EQUIPMENT_FLEET_MASTER ||--o{ RENTAL_CONTRACT_LINES : "allocated_to"
    EQUIPMENT_FLEET_MASTER ||--o{ DAILY_EQUIPMENT_TIMESHEET : "operated_in"
    EQUIPMENT_FLEET_MASTER ||--o{ EQUIPMENT_MAINTENANCE_LOG : "undergoes"
    
    EQUIPMENT_OPERATOR_MASTER ||--o{ RENTAL_CONTRACT_LINES : "assigned_to"
    EQUIPMENT_OPERATOR_MASTER ||--o{ DAILY_EQUIPMENT_TIMESHEET : "logs_hours"

    CLIENT_MASTER {
        string client_id PK
        string client_name
        string cr_number
        string vat_registration_number
        string aramco_vendor_id
        decimal credit_limit_sar
    }

    YARD_LOCATION_MASTER {
        string yard_id PK
        string yard_name
        string city
        string region
        decimal capacity_sqm
    }

    EQUIPMENT_CATEGORY_MASTER {
        string category_id PK
        string category_name
        string capacity_range
    }

    EQUIPMENT_TYPE_MASTER {
        string type_id PK
        string category_id FK
        string type_name
    }

    EQUIPMENT_FLEET_MASTER {
        string equipment_id PK
        string category_id FK
        string type_id FK
        string current_yard_location_id FK
        string equipment_name
        string brand_make
        int year_of_manufacture
        string aramco_sticker_no
        decimal base_monthly_rate_sar
        string availability_status
    }

    EQUIPMENT_OPERATOR_MASTER {
        string operator_id PK
        string assigned_yard_id FK
        string full_name
        string trade_role
        string aramco_cert_badge_no
        date cert_expiry_date
    }

    PROJECT_SITE_MASTER {
        string project_site_id PK
        string client_id FK
        string operating_yard_id FK
        string project_name
        string region
    }

    RENTAL_CONTRACT_HEADER {
        string contract_id PK
        string client_id FK
        string project_site_id FK
        string contract_number
        date contract_start_date
        date contract_end_date
        string contract_status
    }

    RENTAL_CONTRACT_LINES {
        string contract_line_id PK
        string contract_id FK
        string equipment_id FK
        string assigned_operator_id FK
        decimal agreed_rate_sar
        decimal overtime_hourly_rate_sar
        decimal mobilization_charge_sar
    }

    DAILY_EQUIPMENT_TIMESHEET {
        string timesheet_id PK
        string contract_id FK
        string equipment_id FK
        string operator_id FK
        date timesheet_date
        decimal start_hour_meter
        decimal end_hour_meter
        decimal regular_operating_hours
        decimal overtime_hours
        string client_work_permit_number
    }

    EQUIPMENT_MAINTENANCE_LOG {
        string maintenance_id PK
        string equipment_id FK
        string servicing_yard_id FK
        date service_date
        string maintenance_type
        decimal total_cost_sar
        int downtime_days
    }

    RENTAL_BILLING_INVOICE {
        string invoice_id PK
        string contract_id FK
        string client_id FK
        string project_site_id FK
        string invoice_number
        decimal subtotal_amount_sar
        decimal vat_15_percent_sar
        decimal total_invoice_amount_sar
        string client_ses_or_po_number
    }

```

---

# Division 2: Industrial Trading ER Diagram
Visualizes the relationship between product categories, 20 OEM suppliers, 5 distribution warehouses, product catalog with live stock balances, purchase replenishment orders, customer sales orders, delivery receipts, and tax invoices.

```mermaid
erDiagram
    TRADING_CATEGORY_MASTER ||--o{ TRADING_PRODUCT_MASTER : "classifies"
    TRADING_SUPPLIER_MASTER ||--o{ TRADING_PRODUCT_MASTER : "manufactures"
    TRADING_SUPPLIER_MASTER ||--o{ TRADING_PURCHASE_ORDER_HEADER : "receives_po"
    
    TRADING_WAREHOUSE_MASTER ||--o{ TRADING_INVENTORY_BY_WAREHOUSE : "stocks"
    TRADING_WAREHOUSE_MASTER ||--o{ TRADING_PURCHASE_ORDER_HEADER : "destination"
    TRADING_WAREHOUSE_MASTER ||--o{ TRADING_DELIVERY_NOTE : "dispatches_from"
    
    TRADING_PRODUCT_MASTER ||--o{ TRADING_INVENTORY_BY_WAREHOUSE : "stocked_as"
    TRADING_PRODUCT_MASTER ||--o{ TRADING_PURCHASE_ORDER_LINES : "purchased_in"
    TRADING_PRODUCT_MASTER ||--o{ TRADING_SALES_ORDER_LINES : "ordered_in"
    
    TRADING_PURCHASE_ORDER_HEADER ||--|{ TRADING_PURCHASE_ORDER_LINES : "contains"
    
    CLIENT_MASTER ||--o{ TRADING_SALES_ORDER_HEADER : "places"
    CLIENT_MASTER ||--o{ TRADING_DELIVERY_NOTE : "delivered_to"
    CLIENT_MASTER ||--o{ TRADING_SALES_INVOICE : "billed_to"
    
    PROJECT_SITE_MASTER ||--o{ TRADING_SALES_ORDER_HEADER : "destination_site"
    PROJECT_SITE_MASTER ||--o{ TRADING_DELIVERY_NOTE : "ship_to"
    PROJECT_SITE_MASTER ||--o{ TRADING_SALES_INVOICE : "project_ref"
    
    TRADING_SALES_ORDER_HEADER ||--|{ TRADING_SALES_ORDER_LINES : "contains"
    TRADING_SALES_ORDER_HEADER ||--o{ TRADING_DELIVERY_NOTE : "fulfilled_by"
    TRADING_SALES_ORDER_HEADER ||--o{ TRADING_SALES_INVOICE : "invoiced_by"

    TRADING_CATEGORY_MASTER {
        string category_id PK
        string category_name
        string target_industry
    }

    TRADING_SUPPLIER_MASTER {
        string supplier_id PK
        string supplier_name
        string authorized_brand
        string payment_terms
    }

    TRADING_WAREHOUSE_MASTER {
        string warehouse_id PK
        string warehouse_name
        string city
        decimal storage_capacity_sqm
    }

    TRADING_PRODUCT_MASTER {
        string item_sku PK
        string category_id FK
        string preferred_supplier_id FK
        string item_name
        string brand_make
        decimal unit_cost_sar
        decimal unit_selling_price_sar
        decimal quantity_on_hand
        decimal quantity_allocated
        decimal quantity_available
        decimal quantity_sold_ytd
        decimal reorder_level_qty
        string stock_status
    }

    TRADING_INVENTORY_BY_WAREHOUSE {
        string inventory_id PK
        string warehouse_id FK
        string item_sku FK
        string bin_rack_location
        decimal quantity_on_hand
        decimal quantity_available
    }

    TRADING_PURCHASE_ORDER_HEADER {
        string po_id PK
        string supplier_id FK
        string target_warehouse_id FK
        string po_number
        date po_date
        decimal po_total_amount_sar
        string po_status
    }

    TRADING_PURCHASE_ORDER_LINES {
        string po_line_id PK
        string po_id FK
        string item_sku FK
        decimal ordered_quantity
        decimal received_quantity
        decimal unit_cost_sar
        decimal line_total_sar
    }

    TRADING_SALES_ORDER_HEADER {
        string order_id PK
        string client_id FK
        string project_site_id FK
        string order_number
        date order_date
        decimal order_total_amount_sar
        string order_status
    }

    TRADING_SALES_ORDER_LINES {
        string order_line_id PK
        string order_id FK
        string item_sku FK
        decimal ordered_quantity
        decimal unit_selling_price_sar
        decimal line_total_sar
    }

    TRADING_DELIVERY_NOTE {
        string delivery_note_id PK
        string order_id FK
        string client_id FK
        string destination_project_site_id FK
        string dispatch_warehouse_id FK
        date delivery_date
        string transport_vehicle_plate
        string delivery_status
    }

    TRADING_SALES_INVOICE {
        string invoice_id PK
        string order_id FK
        string client_id FK
        string project_site_id FK
        string invoice_number
        decimal subtotal_amount_sar
        decimal vat_15_percent_sar
        decimal total_invoice_amount_sar
        string client_po_number
    }

```

---

# Division 3: Piping & Fabrication ER Diagram
Visualizes the relationship between metallurgical grades (A106, 316L, Duplex), ASME Section IX WPS welding procedures, 3 fabrication shops, job orders, serialized spools with heat numbers, QA NDT inspection logs, delivery notes, and progress invoices.

```mermaid
erDiagram
    FABRICATION_CATEGORY_MASTER ||--o{ PIPING_PRODUCT_CATALOG : "classifies"
    PIPING_METALLURGY_MASTER ||--o{ PIPING_PRODUCT_CATALOG : "specifies_material"
    PIPING_METALLURGY_MASTER ||--o{ PIPE_SPOOL_TRACKING_LINES : "fabrication_alloy"
    WELDING_PROCEDURE_WPS_MASTER ||--o{ PIPE_SPOOL_TRACKING_LINES : "governs_welding"
    FABRICATION_FACILITY_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "assigned_facility"
    FABRICATION_FACILITY_MASTER ||--o{ FABRICATION_DELIVERY_NOTE : "dispatch_facility"

    CLIENT_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "awards_job"
    CLIENT_MASTER ||--o{ FABRICATION_DELIVERY_NOTE : "delivers_to"
    CLIENT_MASTER ||--o{ FABRICATION_SALES_INVOICE : "billed_to"

    PROJECT_SITE_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "site_destination"
    PROJECT_SITE_MASTER ||--o{ FABRICATION_DELIVERY_NOTE : "destination_site"
    PROJECT_SITE_MASTER ||--o{ FABRICATION_SALES_INVOICE : "project_ref"

    FABRICATION_JOB_ORDER_HEADER ||--|{ PIPE_SPOOL_TRACKING_LINES : "tracks_spools"
    FABRICATION_JOB_ORDER_HEADER ||--o{ SPOOL_QA_INSPECTION_LOG : "qa_audits"
    FABRICATION_JOB_ORDER_HEADER ||--o{ FABRICATION_DELIVERY_NOTE : "dispatched_by"
    FABRICATION_JOB_ORDER_HEADER ||--o{ FABRICATION_SALES_INVOICE : "billed_under"

    PIPE_SPOOL_TRACKING_LINES ||--o{ SPOOL_QA_INSPECTION_LOG : "inspected_in"

    PIPING_METALLURGY_MASTER {
        string material_code PK
        string material_family
        string standard_spec
        string aramco_spec_class
        decimal corrosion_allowance_mm
    }

    WELDING_PROCEDURE_WPS_MASTER {
        string wps_number PK
        string welding_process
        string base_metal_p_number
        string pwht_requirement
        string aramco_approval_status
    }

    FABRICATION_FACILITY_MASTER {
        string facility_id PK
        string facility_name
        string yard_location
        decimal monthly_spool_capacity_dia_inch
    }

    PIPING_PRODUCT_CATALOG {
        string product_id PK
        string material_code FK
        string product_name
        decimal unit_cost_sar
        decimal unit_selling_price_sar
        decimal quantity_on_hand
        decimal quantity_allocated
        decimal quantity_available
        decimal quantity_sold_ytd
    }

    FABRICATION_JOB_ORDER_HEADER {
        string job_order_id PK
        string client_id FK
        string project_site_id FK
        string fabrication_facility_id FK
        string job_order_number
        decimal total_diameter_inches
        decimal contract_value_sar
        string job_status
    }

    PIPE_SPOOL_TRACKING_LINES {
        string spool_id PK
        string job_order_id FK
        string material_code FK
        string wps_number FK
        string drawing_iso_number
        string heat_number
        int weld_count
        decimal diameter_inches
        string ndt_clearance_status
        decimal hydro_test_pressure_bar
    }

    SPOOL_QA_INSPECTION_LOG {
        string qa_log_id PK
        string spool_id FK
        string job_order_id FK
        string ndt_method
        string test_verdict
        string aramco_inspector_badge
    }

    FABRICATION_DELIVERY_NOTE {
        string delivery_note_id PK
        string job_order_id FK
        string client_id FK
        string destination_project_site_id FK
        string dispatch_facility_id FK
        int delivered_spools_count
        string carrier_lowbed_plate
    }

    FABRICATION_SALES_INVOICE {
        string invoice_id PK
        string job_order_id FK
        string client_id FK
        string project_site_id FK
        decimal subtotal_amount_sar
        decimal vat_15_percent_sar
        decimal total_invoice_amount_sar
        string client_ses_or_po_reference
    }

```

---

# Division 4: Healthcare & Medical Supplies (Raqwani Medicals) ER Diagram
Visualizes the relationship between medical categories, turnkey ambulance & rig clinic fleet rentals (ALS/BLS, JHAH portable clinics), product catalog with SFDA registration, pharmaceutical batch/lot tracking, supply agreements, and biomedical calibration logs.

```mermaid
erDiagram
    MEDICAL_CATEGORY_MASTER ||--o{ MEDICAL_PRODUCT_CATALOG : "classifies"
    MEDICAL_PRODUCT_CATALOG ||--o{ MEDICAL_BATCH_INVENTORY : "batches"
    MEDICAL_PRODUCT_CATALOG ||--o{ MEDICAL_BIOMEDICAL_SERVICE_LOG : "calibrated_in"
    
    CLIENT_MASTER ||--o{ MEDICAL_CONTRACT_HEADER : "signs_contract"
    CLIENT_MASTER ||--o{ MEDICAL_DISPATCH_DELIVERY_NOTE : "consignee"
    CLIENT_MASTER ||--o{ MEDICAL_SALES_INVOICE : "billed_to"
    
    PROJECT_SITE_MASTER ||--o{ MEDICAL_CONTRACT_HEADER : "location_deployed"
    
    MEDICAL_CONTRACT_HEADER ||--|{ MEDICAL_ORDER_AND_DEPLOYMENT_LINES : "contains"
    MEDICAL_CONTRACT_HEADER ||--o{ MEDICAL_DISPATCH_DELIVERY_NOTE : "dispatches"
    MEDICAL_CONTRACT_HEADER ||--o{ MEDICAL_SALES_INVOICE : "invoices"
    
    MEDICAL_AMBULANCE_CLINIC_FLEET ||--o{ MEDICAL_ORDER_AND_DEPLOYMENT_LINES : "deployed_in"
    MEDICAL_PRODUCT_CATALOG ||--o{ MEDICAL_ORDER_AND_DEPLOYMENT_LINES : "supplied_in"

    MEDICAL_CATEGORY_MASTER {
        string category_id PK
        string category_name
        string sfda_classification
    }

    MEDICAL_SERVICE_CATALOG {
        string service_code PK
        string service_name
        string compliance_standard
        decimal standard_rate_sar
    }

    MEDICAL_AMBULANCE_CLINIC_FLEET {
        string unit_id PK
        string unit_type
        string make_model_or_size
        string plate_or_serial_no
        string compliance_rating
        decimal monthly_rate_sar
        string rental_status
    }

    MEDICAL_PRODUCT_CATALOG {
        string product_id PK
        string category_id FK
        string product_name
        string sfda_mdma_number
        string storage_condition
        decimal unit_price_sar
        decimal quantity_on_hand
        decimal quantity_allocated
        decimal quantity_available
        decimal quantity_sold_ytd
    }

    MEDICAL_BATCH_INVENTORY {
        string batch_id PK
        string product_id FK
        string warehouse_id FK
        string batch_lot_number
        date manufacture_date
        date expiry_date
        int batch_quantity
        string sfda_release_status
    }

    MEDICAL_CONTRACT_HEADER {
        string contract_id PK
        string client_id FK
        string assigned_project_site_id FK
        string contract_number
        string contract_type
        decimal total_contract_value_sar
        string contract_status
    }

    MEDICAL_ORDER_AND_DEPLOYMENT_LINES {
        string order_line_id PK
        string contract_id FK
        string line_type
        string reference_id
        string batch_lot_number
        decimal quantity_or_duration
        decimal line_total_sar
    }

    MEDICAL_DISPATCH_DELIVERY_NOTE {
        string delivery_note_id PK
        string contract_id FK
        string client_id FK
        string dispatch_depot_id FK
        date delivery_date
        string temperature_datalogger_check
        string handover_inspection_status
    }

    MEDICAL_BIOMEDICAL_SERVICE_LOG {
        string service_log_id PK
        string product_id FK
        string serial_number
        date calibration_date
        date next_calibration_due
        string test_equipment_used
        string sfda_cert_number
    }

    MEDICAL_SALES_INVOICE {
        string invoice_id PK
        string contract_id FK
        string client_id FK
        decimal subtotal_amount_sar
        decimal vat_15_percent_sar
        decimal total_invoice_amount_sar
        string client_ses_or_po_reference
        string zatca_qr_uuid
    }

```

---

# Division 5: Ecotech — Shutdown, Chemical Cleaning & Oil Flushing ER Diagram
Visualizes the relationship between 8 industrial disciplines (N2/He leak testing, HVOF, pigging), specialized mobile skids, chemical & pig catalog with live stock, cleanliness criteria (NAS 5/6, ISO 4406), turnaround work orders, loop execution lines ($Re > 4,000$), QA lab logs, and mobilization notes.

```mermaid
erDiagram
    ECOTECH_SERVICE_DISCIPLINE_MASTER ||--o{ ECOTECH_SPECIALIZED_FLEET_MASTER : "classifies_fleet"
    ECOTECH_SERVICE_DISCIPLINE_MASTER ||--o{ ECOTECH_WORK_ORDER_HEADER : "defines_scope"
    ECOTECH_CLEANLINESS_STANDARD_MASTER ||--o{ ECOTECH_SERVICE_EXECUTION_JOB_LINES : "target_spec"
    
    CLIENT_MASTER ||--o{ ECOTECH_WORK_ORDER_HEADER : "issues_work_order"
    CLIENT_MASTER ||--o{ ECOTECH_EQUIPMENT_MOBILIZATION_NOTE : "mobilizes_for"
    CLIENT_MASTER ||--o{ ECOTECH_SALES_INVOICE : "billed_to"
    
    ECOTECH_TURNAROUND_PROJECT_MASTER ||--o{ ECOTECH_WORK_ORDER_HEADER : "houses_orders"
    PROJECT_SITE_MASTER ||--o{ ECOTECH_WORK_ORDER_HEADER : "refinery_site"
    
    ECOTECH_WORK_ORDER_HEADER ||--|{ ECOTECH_SERVICE_EXECUTION_JOB_LINES : "executes_loops"
    ECOTECH_WORK_ORDER_HEADER ||--o{ ECOTECH_LAB_TEST_AND_INSPECTION_LOG : "tests_circuits"
    ECOTECH_WORK_ORDER_HEADER ||--o{ ECOTECH_EQUIPMENT_MOBILIZATION_NOTE : "mobilizes"
    ECOTECH_WORK_ORDER_HEADER ||--o{ ECOTECH_SALES_INVOICE : "progress_billing"
    
    ECOTECH_SPECIALIZED_FLEET_MASTER ||--o{ ECOTECH_EQUIPMENT_MOBILIZATION_NOTE : "deployed_unit"

    ECOTECH_SERVICE_DISCIPLINE_MASTER {
        string discipline_code PK
        string discipline_name
        string governing_standard
        string execution_methodology
    }

    ECOTECH_SPECIALIZED_FLEET_MASTER {
        string equipment_id PK
        string discipline_code FK
        string equipment_name
        string rated_capacity_and_spec
        string power_rating_and_atex
        decimal monthly_rate_sar
        string rental_status
    }

    ECOTECH_CHEMICAL_AND_PIGGING_CATALOG {
        string item_id PK
        string item_category
        string item_name
        string un_hazmat_code
        decimal unit_price_sar
        decimal quantity_on_hand
        decimal quantity_allocated
        decimal quantity_available
        decimal quantity_consumed_ytd
    }

    ECOTECH_CLEANLINESS_STANDARD_MASTER {
        string standard_code PK
        string standard_family
        string cleanliness_level
        string equivalent_iso_4406
    }

    ECOTECH_TURNAROUND_PROJECT_MASTER {
        string project_id PK
        string project_name
        string client_name
        string location
        string turnaround_scope
    }

    ECOTECH_WORK_ORDER_HEADER {
        string work_order_id PK
        string client_id FK
        string turnaround_project_id FK
        string primary_discipline_code FK
        string assigned_project_site_id FK
        string work_order_number
        decimal total_contract_value_sar
        string work_order_status
    }

    ECOTECH_SERVICE_EXECUTION_JOB_LINES {
        string job_line_id PK
        string work_order_id FK
        string circuit_loop_tag
        decimal system_volume_liters
        int reynolds_number_achieved
        int flushing_duration_hours
        string pre_cleaning_condition
        string target_cleanliness_spec
        string achieved_cleanliness_level
    }

    ECOTECH_LAB_TEST_AND_INSPECTION_LOG {
        string test_id PK
        string work_order_id FK
        string circuit_loop_tag
        string achieved_iso4406_code
        string achieved_nas_1638_class
        decimal moisture_content_karl_fischer_ppm
        string test_verdict
        string inspector_badge_number
    }

    ECOTECH_EQUIPMENT_MOBILIZATION_NOTE {
        string mobilization_note_id PK
        string work_order_id FK
        string client_id FK
        string mobilized_equipment_id FK
        string hazmat_chemical_permit_no
        string mobilization_status
    }

    ECOTECH_SALES_INVOICE {
        string invoice_id PK
        string work_order_id FK
        string client_id FK
        decimal subtotal_amount_sar
        decimal vat_15_percent_sar
        decimal total_invoice_amount_sar
        string client_ses_or_po_reference
        string zatca_qr_uuid
    }

```

---

# Division 6: Metro — Construction & Maintenance ER Diagram
Visualizes the relationship between 8 construction trades (Civil, PEB Steel, HCIS Fencing, MEP HVAC, LACS Security), mega infrastructure projects, CSI MasterFormat BOQ items, construction materials with live inventory, certified manpower, prime contracts, progress measurement lines, site inspection requests (WIR/RFI), and interim payment certificates (IPC).

```mermaid
erDiagram
    METRO_TRADE_DISCIPLINE_MASTER ||--o{ METRO_BOQ_BILL_OF_QUANTITIES_MASTER : "structures_boq"
    METRO_TRADE_DISCIPLINE_MASTER ||--o{ METRO_CONSTRUCTION_MATERIAL_CATALOG : "material_discipline"
    METRO_TRADE_DISCIPLINE_MASTER ||--o{ METRO_SKILLED_MANPOWER_MASTER : "trade_lead"
    
    CLIENT_MASTER ||--o{ METRO_PRIME_CONTRACT_HEADER : "awards_contract"
    CLIENT_MASTER ||--o{ METRO_INTERIM_PAYMENT_CERTIFICATE_INVOICE : "billed_to"
    
    METRO_CONSTRUCTION_PROJECT_MASTER ||--o{ METRO_PRIME_CONTRACT_HEADER : "project_scope"
    PROJECT_SITE_MASTER ||--o{ METRO_PRIME_CONTRACT_HEADER : "site_location"
    
    METRO_PRIME_CONTRACT_HEADER ||--|{ METRO_PROGRESS_MEASUREMENT_LINES : "tracks_progress"
    METRO_PRIME_CONTRACT_HEADER ||--o{ METRO_SITE_INSPECTION_REQUEST_QA_LOG : "site_inspections"
    METRO_PRIME_CONTRACT_HEADER ||--o{ METRO_MATERIAL_SITE_DELIVERY_NOTE : "receives_materials"
    METRO_PRIME_CONTRACT_HEADER ||--o{ METRO_INTERIM_PAYMENT_CERTIFICATE_INVOICE : "claims_ipc"
    
    METRO_BOQ_BILL_OF_QUANTITIES_MASTER ||--o{ METRO_PROGRESS_MEASUREMENT_LINES : "measures_work"
    METRO_CONSTRUCTION_MATERIAL_CATALOG ||--o{ METRO_MATERIAL_SITE_DELIVERY_NOTE : "delivered_to_site"

    METRO_TRADE_DISCIPLINE_MASTER {
        string trade_code PK
        string trade_name
        string division_sector
        string governing_standard
    }

    METRO_CONSTRUCTION_PROJECT_MASTER {
        string project_id PK
        string project_name
        string client_name
        string project_location
        string primary_sector
    }

    METRO_BOQ_BILL_OF_QUANTITIES_MASTER {
        string boq_code PK
        string trade_code FK
        string item_description
        string unit_of_measure
        decimal standard_unit_rate_sar
        string engineering_spec_reference
    }

    METRO_CONSTRUCTION_MATERIAL_CATALOG {
        string material_id PK
        string trade_code FK
        string material_name
        decimal unit_price_sar
        decimal quantity_on_hand
        decimal quantity_allocated
        decimal quantity_available
        decimal quantity_consumed_ytd
    }

    METRO_SKILLED_MANPOWER_MASTER {
        string manpower_id PK
        string trade_discipline_code FK
        string full_name
        string job_title
        string professional_credentials
        string aramco_or_sce_badge_number
    }

    METRO_PRIME_CONTRACT_HEADER {
        string contract_id PK
        string client_id FK
        string project_id FK
        string assigned_project_site_id FK
        string contract_number
        decimal total_contract_value_sar
        string contract_status
    }

    METRO_PROGRESS_MEASUREMENT_LINES {
        string progress_line_id PK
        string contract_id FK
        string boq_code FK
        decimal contract_planned_quantity
        decimal installed_cumulative_quantity
        decimal unit_rate_sar
        decimal earned_value_sar
        decimal progress_percentage
    }

    METRO_SITE_INSPECTION_REQUEST_QA_LOG {
        string inspection_request_id PK
        string contract_id FK
        string inspection_type
        date inspection_date
        string inspection_result
        string inspector_badge_id
    }

    METRO_MATERIAL_SITE_DELIVERY_NOTE {
        string delivery_note_id PK
        string contract_id FK
        string material_id FK
        decimal delivered_quantity
        date delivery_date
        string mill_test_certificate_ref
    }

    METRO_INTERIM_PAYMENT_CERTIFICATE_INVOICE {
        string ipc_invoice_id PK
        string contract_id FK
        string client_id FK
        decimal gross_work_done_sar
        decimal contract_retention_10_percent_sar
        decimal net_subtotal_amount_sar
        decimal vat_15_percent_sar
        decimal total_amount_payable_sar
        string client_ses_or_po_reference
        string zatca_qr_uuid
    }

```
