# Yahya Ahmed Raqwani Co. Ltd. - Ecotech Shutdown and Industrial Services
## Entity-Relationship (ER) Diagram (Fully Normalized with Consumption Bridge)

Visualizes table relationships, cardinalities, primary keys (PK), and foreign keys (FK) for **Ecotech Shutdown and Industrial Services**.

```mermaid
erDiagram
    ECOTECH_SERVICE_DISCIPLINE_MASTER ||--o{ ECOTECH_SPECIALIZED_FLEET_MASTER : "classifies_fleet"
    ECOTECH_SERVICE_DISCIPLINE_MASTER ||--o{ ECOTECH_WORK_ORDER_HEADER : "defines_scope"
    ECOTECH_CLEANLINESS_STANDARD_MASTER ||--o{ ECOTECH_SERVICE_EXECUTION_JOB_LINES : "specifies_target"
    ECOTECH_CLEANLINESS_STANDARD_MASTER ||--o{ ECOTECH_LAB_TEST_AND_INSPECTION_LOG : "evaluates_against"
    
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

    ECOTECH_SERVICE_EXECUTION_JOB_LINES ||--|{ ECOTECH_JOB_CHEMICAL_CONSUMPTION_LINES : "consumes_reagents"
    ECOTECH_CHEMICAL_AND_PIGGING_CATALOG ||--o{ ECOTECH_JOB_CHEMICAL_CONSUMPTION_LINES : "chemical_reagents"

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
        string make_model
        decimal monthly_rate_sar
        string rental_status
    }

    ECOTECH_CHEMICAL_AND_PIGGING_CATALOG {
        string item_id PK
        string item_category
        string item_name
        string un_hazmat_code
        decimal unit_cost_sar
        decimal quantity_on_hand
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
        string target_cleanliness_standard_code FK
        string circuit_loop_tag
        decimal system_volume_liters
        int reynolds_number_achieved
        int flushing_duration_hours
        string circuit_status
    }

    ECOTECH_JOB_CHEMICAL_CONSUMPTION_LINES {
        string consumption_line_id PK
        string job_line_id FK
        string item_id FK
        string chemical_name
        decimal dosage_quantity_liters_or_kg
        decimal unit_cost_sar
        decimal total_chemical_cost_sar
        string injection_stage
    }

    ECOTECH_LAB_TEST_AND_INSPECTION_LOG {
        string test_id PK
        string work_order_id FK
        string standard_code FK
        string circuit_loop_tag
        string achieved_iso4406_code
        string achieved_nas_1638_class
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
    }
```
