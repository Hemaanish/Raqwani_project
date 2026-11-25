# Yahya Ahmed Raqwani Co. Ltd. - Healthcare and Medical Supplies
## Entity-Relationship (ER) Diagram (Fully Normalized with Polymorphic Bridge)

Visualizes table relationships, cardinalities, primary keys (PK), and foreign keys (FK) for **Healthcare and Medical Supplies**.

```mermaid
erDiagram
    MEDICAL_CATEGORY_MASTER ||--o{ MEDICAL_PRODUCT_CATALOG : "classifies"
    MEDICAL_PRODUCT_CATALOG ||--o{ MEDICAL_BATCH_INVENTORY : "batches"
    MEDICAL_PRODUCT_CATALOG ||--o{ MEDICAL_BIOMEDICAL_SERVICE_LOG : "calibrated_in"
    
    MEDICAL_SERVICE_CATALOG ||--o{ MEDICAL_AMBULANCE_CLINIC_FLEET : "defines_tariff"

    CLIENT_MASTER ||--o{ MEDICAL_CONTRACT_HEADER : "signs_contract"
    CLIENT_MASTER ||--o{ MEDICAL_DISPATCH_DELIVERY_NOTE : "consignee"
    CLIENT_MASTER ||--o{ MEDICAL_SALES_INVOICE : "billed_to"
    
    PROJECT_SITE_MASTER ||--o{ MEDICAL_CONTRACT_HEADER : "location_deployed"
    PROJECT_SITE_MASTER ||--o{ MEDICAL_DISPATCH_DELIVERY_NOTE : "delivery_site"
    PROJECT_SITE_MASTER ||--o{ MEDICAL_SALES_INVOICE : "site_ref"
    
    MEDICAL_CONTRACT_HEADER ||--|{ MEDICAL_ORDER_AND_DEPLOYMENT_LINES : "order_lines"
    MEDICAL_CONTRACT_HEADER ||--o{ MEDICAL_DISPATCH_DELIVERY_NOTE : "dispatched_via"
    MEDICAL_CONTRACT_HEADER ||--o{ MEDICAL_SALES_INVOICE : "billed_in"
    
    MEDICAL_PRODUCT_CATALOG ||--o{ MEDICAL_ORDER_AND_DEPLOYMENT_LINES : "supplies_ordered"
    MEDICAL_AMBULANCE_CLINIC_FLEET ||--o{ MEDICAL_ORDER_AND_DEPLOYMENT_LINES : "fleet_deployed"

    MEDICAL_CATEGORY_MASTER {
        string category_id PK
        string category_name
        string sfda_classification
    }

    MEDICAL_SERVICE_CATALOG {
        string service_code PK
        string service_name
        string service_category
        string compliance_standard
        decimal standard_rate_sar
    }

    MEDICAL_PRODUCT_CATALOG {
        string product_id PK
        string category_id FK
        string product_name
        string sfda_mdma_number
        decimal unit_cost_sar
        decimal unit_price_sar
        decimal quantity_on_hand
        string stock_status
    }

    MEDICAL_BATCH_INVENTORY {
        string batch_id PK
        string product_id FK
        string batch_lot_number
        date expiry_date
        decimal batch_quantity
        string storage_temp_verified_celsius
    }

    MEDICAL_AMBULANCE_CLINIC_FLEET {
        string unit_id PK
        string service_code FK
        string unit_type
        string make_model_or_size
        string plate_or_serial_no
        decimal daily_rate_sar
        decimal monthly_rate_sar
        string rental_status
    }

    MEDICAL_CONTRACT_HEADER {
        string contract_id PK
        string client_id FK
        string assigned_project_site_id FK
        string contract_number
        string contract_type
        date start_date
        date end_date
        decimal total_contract_value_sar
        string contract_status
    }

    MEDICAL_ORDER_AND_DEPLOYMENT_LINES {
        string order_line_id PK
        string contract_id FK
        string line_type
        string reference_id FK
        string item_description
        decimal quantity_or_duration
        decimal unit_rate_sar
        decimal line_total_sar
        string deployment_location
    }

    MEDICAL_DISPATCH_DELIVERY_NOTE {
        string delivery_note_id PK
        string contract_id FK
        string client_id FK
        string destination_site_name
        date delivery_date
        decimal temperature_datalogger_check
        string handover_inspection_status
    }

    MEDICAL_BIOMEDICAL_SERVICE_LOG {
        string service_log_id PK
        string product_id FK
        string device_name
        string serial_number
        date calibration_date
        string inspection_result
        string sfda_cert_number
    }

    MEDICAL_SALES_INVOICE {
        string invoice_id PK
        string contract_id FK
        string client_id FK
        string invoice_number
        decimal subtotal_amount_sar
        decimal vat_15_percent_sar
        decimal total_invoice_amount_sar
        string payment_status
    }
```
