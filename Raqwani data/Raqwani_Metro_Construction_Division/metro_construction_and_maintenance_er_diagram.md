# Yahya Ahmed Raqwani Co. Ltd. - Metro Construction and Maintenance
## Entity-Relationship (ER) Diagram

Visualizes table relationships, cardinalities, primary keys (PK), and foreign keys (FK) for **Metro Construction and Maintenance**.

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
