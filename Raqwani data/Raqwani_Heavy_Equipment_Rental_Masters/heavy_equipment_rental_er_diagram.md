# Yahya Ahmed Raqwani Co. Ltd. - Heavy Equipment Rental
## Entity-Relationship (ER) Diagram

Visualizes table relationships, cardinalities, primary keys (PK), and foreign keys (FK) for **Heavy Equipment Rental**.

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
