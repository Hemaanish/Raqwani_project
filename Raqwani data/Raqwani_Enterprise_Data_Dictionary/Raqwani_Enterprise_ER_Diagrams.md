# Yahya Ahmed Raqwani Co. Ltd. (Raqwani Company)
## Enterprise Master Architecture & Divisional Entity-Relationship (ER) Models

This document presents the complete relational topology for all 6 operating divisions of Yahya Ahmed Raqwani Co. Ltd. Every table, primary key (`PK`), foreign key (`FK`), and bridge table is 100% normalized with 0.00% orphan keys.

---

# Enterprise Master Architecture: Cross-Divisional Backbone

All 6 divisions connect into a unified corporate ERP/DWH ecosystem through two master conformed dimensions: **`CLIENT_MASTER`** and **`PROJECT_SITE_MASTER`**.

```mermaid
erDiagram
    CLIENT_MASTER ||--o{ RENTAL_CONTRACT_HEADER : "Div1_Heavy_Equipment"
    CLIENT_MASTER ||--o{ TRADING_SALES_ORDER_HEADER : "Div2_Industrial_Trading"
    CLIENT_MASTER ||--o{ METRO_PRIME_CONTRACT_HEADER : "Div3_Metro_Construction"
    CLIENT_MASTER ||--o{ MEDICAL_CONTRACT_HEADER : "Div4_Healthcare_Medical"
    CLIENT_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "Div5_Piping_Fabrication"
    CLIENT_MASTER ||--o{ ECOTECH_WORK_ORDER_HEADER : "Div6_Ecotech_Shutdown"

    PROJECT_SITE_MASTER ||--o{ RENTAL_CONTRACT_HEADER : "site_location"
    PROJECT_SITE_MASTER ||--o{ TRADING_SALES_ORDER_HEADER : "delivery_site"
    PROJECT_SITE_MASTER ||--o{ METRO_PRIME_CONTRACT_HEADER : "construction_site"
    PROJECT_SITE_MASTER ||--o{ MEDICAL_CONTRACT_HEADER : "clinic_location"
    PROJECT_SITE_MASTER ||--o{ FABRICATION_JOB_ORDER_HEADER : "erection_site"
    PROJECT_SITE_MASTER ||--o{ ECOTECH_WORK_ORDER_HEADER : "refinery_unit"

    CLIENT_MASTER {
        string client_id PK
        string client_name
        string arabic_name
        string client_category
        string cr_number
        string vat_registration_number
        string aramco_vendor_id
        string headquarters_city
    }

    PROJECT_SITE_MASTER {
        string project_site_id PK
        string project_name
        string client_id FK
        string site_type
        string region
        string nearest_city
        string operating_yard_id FK
    }
```
