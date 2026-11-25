# Yahya Ahmed Raqwani Co. Ltd. - Healthcare and Medical Supplies
## Entity-Relationship (ER) Diagram

Visualizes table relationships, cardinalities, primary keys (PK), and foreign keys (FK) for **Healthcare and Medical Supplies**.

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
