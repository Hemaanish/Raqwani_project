# Yahya Ahmed Raqwani Co. Ltd. - Piping and Fabrication
## Entity-Relationship (ER) Diagram (Fully Normalized with BOM Bridge)

Visualizes table relationships, cardinalities, primary keys (PK), and foreign keys (FK) for **Piping and Fabrication**.

```mermaid
erDiagram
    FABRICATION_CATEGORY_MASTER ||--o{ PIPING_PRODUCT_CATALOG : "classifies"
    PIPING_METALLURGY_MASTER ||--o{ PIPE_SPOOL_TRACKING_LINES : "specifies_alloy"
    WELDING_PROCEDURE_WPS_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "qualified_wps"
    FABRICATION_FACILITY_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "assigned_facility"
    FABRICATION_FACILITY_MASTER ||--o{ FABRICATION_DELIVERY_NOTE : "dispatch_facility"

    CLIENT_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "awards_order"
    CLIENT_MASTER ||--o{ FABRICATION_DELIVERY_NOTE : "consignee"
    CLIENT_MASTER ||--o{ FABRICATION_SALES_INVOICE : "billed_to"
    
    PROJECT_SITE_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "plant_location"
    PROJECT_SITE_MASTER ||--o{ FABRICATION_DELIVERY_NOTE : "ship_to_site"
    PROJECT_SITE_MASTER ||--o{ FABRICATION_SALES_INVOICE : "project_ref"

    FABRICATION_JOB_ORDER_HEADER ||--|{ PIPE_SPOOL_TRACKING_LINES : "fabricates"
    FABRICATION_JOB_ORDER_HEADER ||--o{ FABRICATION_DELIVERY_NOTE : "fulfills"
    FABRICATION_JOB_ORDER_HEADER ||--o{ FABRICATION_SALES_INVOICE : "invoices"

    PIPE_SPOOL_TRACKING_LINES ||--|{ PIPE_SPOOL_BOM_COMPONENT_LINES : "consumes_components"
    PIPING_PRODUCT_CATALOG ||--o{ PIPE_SPOOL_BOM_COMPONENT_LINES : "component_stock"

    PIPE_SPOOL_TRACKING_LINES ||--o{ SPOOL_QA_INSPECTION_LOG : "qa_cleared_in"

    FABRICATION_CATEGORY_MASTER {
        string dimension_id PK
        string dimension_name
        string tagline
        string key_elements
    }

    PIPING_PRODUCT_CATALOG {
        string item_sku PK
        string dimension_id FK
        string component_category
        string brand_manufacturer
        string item_description
        string material_grade
        decimal unit_cost_sar
        decimal quantity_on_hand
    }

    PIPING_METALLURGY_MASTER {
        string material_code PK
        string material_family
        string standard_spec
        string aramco_spec_class
    }

    WELDING_PROCEDURE_WPS_MASTER {
        string wps_id PK
        string procedure_title
        string welding_process
        string base_material_p_number
        string aramco_approval_code
    }

    FABRICATION_FACILITY_MASTER {
        string facility_id PK
        string facility_name
        string city
        string aramco_approved_shop
    }

    FABRICATION_JOB_ORDER_HEADER {
        string job_order_id PK
        string client_id FK
        string project_site_id FK
        string qualified_wps_id FK
        string fabrication_facility_id FK
        string job_order_number
        decimal contract_value_sar
        string job_order_status
    }

    PIPE_SPOOL_TRACKING_LINES {
        string spool_id PK
        string job_order_id FK
        string material_code FK
        string spool_tag_number
        string isometric_drawing_number
        decimal spool_diameter_inches
        string spool_status
    }

    PIPE_SPOOL_BOM_COMPONENT_LINES {
        string bom_line_id PK
        string spool_id FK
        string item_sku FK
        string component_category
        decimal component_quantity
        decimal unit_cost_sar
        decimal extended_cost_sar
        string installation_status
    }

    SPOOL_QA_INSPECTION_LOG {
        string inspection_id PK
        string spool_id FK
        string job_order_id FK
        string inspection_type
        string test_result
        string client_tpi_signoff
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
