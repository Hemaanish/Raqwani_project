# Yahya Ahmed Raqwani Co. Ltd. - Industrial Trading
## Entity-Relationship (ER) Diagram

Visualizes table relationships, cardinalities, primary keys (PK), and foreign keys (FK) for **Industrial Trading**.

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
