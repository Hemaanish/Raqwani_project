# Yahya Ahmed Raqwani Co. Ltd. - Piping and Fabrication
## Entity-Relationship (ER) Diagram

Visualizes table relationships, cardinalities, primary keys (PK), and foreign keys (FK) for **Piping and Fabrication**.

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
