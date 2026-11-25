# Yahya Ahmed Raqwani Co. Ltd. - Division 2: Industrial Trading
## Data Dictionary & Column Metadata

This document provides the complete schema metadata, technical data types, key constraints, functional descriptions, and business justifications for every table and column in **Industrial Trading**.

---

### Table: `trading_category_master.csv`
**Classification:** Master Table | **Columns:** 5

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `category_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique category/dimension taxonomy code. | Primary Key classifying products, equipment, and services into structured domains. |
| `category_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the category name attribute. | Required for operational execution, workflow management, and reporting. |
| `tagline` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the tagline attribute. | Required for operational execution, workflow management, and reporting. |
| `description` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the description attribute. | Required for operational execution, workflow management, and reporting. |
| `target_industry` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the target industry attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `trading_delivery_note.csv`
**Classification:** Transaction Table | **Columns:** 11

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `delivery_note_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction delivery_note_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `delivery_note_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the delivery note number attribute. | Required for operational execution, workflow management, and reporting. |
| `order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES order_header(order_id)` | NO | Foreign key referencing master agreement header (order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `destination_project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `dispatch_warehouse_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES warehouse_master(warehouse_id)` | NO | Foreign key referencing physical warehouse depot. | Identifies stocking location, dispatch point, and regional inventory custody. |
| `delivery_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for delivery. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `transport_vehicle_plate` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the transport vehicle plate attribute. | Required for operational execution, workflow management, and reporting. |
| `driver_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the driver name attribute. | Required for operational execution, workflow management, and reporting. |
| `received_by_representative` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the received by representative attribute. | Required for operational execution, workflow management, and reporting. |
| `delivery_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for delivery. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_inventory_by_warehouse.csv`
**Classification:** Master Table | **Columns:** 8

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `inventory_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the inventory id attribute. | Required for operational execution, workflow management, and reporting. |
| `warehouse_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES warehouse_master(warehouse_id)` | NO | Foreign key referencing physical warehouse depot. | Identifies stocking location, dispatch point, and regional inventory custody. |
| `item_sku` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES trading_product_master(item_sku)` | NO | Foreign key referencing product SKU in trading master. | Links order lines and warehouse inventory bins to catalog pricing and specs. |
| `bin_rack_location` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the bin rack location attribute. | Required for operational execution, workflow management, and reporting. |
| `quantity_on_hand` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Total physical units currently located inside warehouse/depot bins. | Reflects audited physical stock residing on shelves, racks, and laydown yards. |
| `quantity_allocated` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Stock committed to active sales orders or ongoing project mobilizations. | Locks inventory to prevent double-booking while awaiting staging and dispatch. |
| `quantity_available` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Net unreserved stock immediately free for quotation or assignment. | Primary operational metric: `quantity_available = quantity_on_hand - quantity_allocated`. |
| `last_stock_count_date` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (last_stock_count_date). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |

---

### Table: `trading_product_master.csv`
**Classification:** Master Table | **Columns:** 17

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `item_sku` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique Stock Keeping Unit (SKU) identifier. | Primary Key ensuring exact tracking across procurement, stock balances, and sales orders. |
| `category_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES category_master(category_id)` | NO | Foreign key referencing parent category. | Enables hierarchical taxonomy roll-ups and reporting categorization. |
| `preferred_supplier_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the preferred supplier id attribute. | Required for operational execution, workflow management, and reporting. |
| `item_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item name attribute. | Required for operational execution, workflow management, and reporting. |
| `brand_make` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the brand make attribute. | Required for operational execution, workflow management, and reporting. |
| `model_part_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the model part number attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_of_measure` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the unit of measure attribute. | Required for operational execution, workflow management, and reporting. |
| `unit_cost_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): unit_cost_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `unit_selling_price_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `quantity_on_hand` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Total physical units currently located inside warehouse/depot bins. | Reflects audited physical stock residing on shelves, racks, and laydown yards. |
| `quantity_allocated` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Stock committed to active sales orders or ongoing project mobilizations. | Locks inventory to prevent double-booking while awaiting staging and dispatch. |
| `quantity_available` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Net unreserved stock immediately free for quotation or assignment. | Primary operational metric: `quantity_available = quantity_on_hand - quantity_allocated`. |
| `quantity_sold_ytd` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Cumulative quantity sold or consumed year-to-date in current fiscal year. | Informs supply chain replenishment velocity, annual demand forecasting, and turnover ratios. |
| `total_sales_value_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `reorder_level_qty` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Minimum stock threshold triggering automated purchase replenishment. | Guarantees continuous stock availability accounting for international supplier lead times. |
| `safety_stock_qty` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (safety_stock_qty). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `stock_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for stock. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_purchase_order_header.csv`
**Classification:** Transaction Table | **Columns:** 9

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `po_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES po_header(po_id)` | NO | Foreign key referencing master agreement header (po_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `po_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the po number attribute. | Required for operational execution, workflow management, and reporting. |
| `supplier_id` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the supplier id attribute. | Required for operational execution, workflow management, and reporting. |
| `supplier_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the supplier name attribute. | Required for operational execution, workflow management, and reporting. |
| `target_warehouse_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES warehouse_master(warehouse_id)` | NO | Foreign key referencing physical warehouse depot. | Identifies stocking location, dispatch point, and regional inventory custody. |
| `po_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for po. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `delivery_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for delivery. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `po_total_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `po_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for po. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_purchase_order_lines.csv`
**Classification:** Transaction Table | **Columns:** 8

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `po_line_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique surrogate primary key for this transaction line item. | Enables granular line-level pricing, batch allocation, and individual status tracking. |
| `po_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES po_header(po_id)` | NO | Foreign key referencing master agreement header (po_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `item_sku` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES trading_product_master(item_sku)` | NO | Foreign key referencing product SKU in trading master. | Links order lines and warehouse inventory bins to catalog pricing and specs. |
| `item_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item name attribute. | Required for operational execution, workflow management, and reporting. |
| `ordered_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (ordered_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `received_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (received_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `unit_cost_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Monetary value in Saudi Riyals (SAR): unit_cost_sar. | Commercial valuation attribute tracked under Saudi Arabian monetary accounting standards. |
| `line_total_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |

---

### Table: `trading_sales_invoice.csv`
**Classification:** Transaction Table | **Columns:** 12

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `invoice_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction invoice_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `invoice_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the invoice number attribute. | Required for operational execution, workflow management, and reporting. |
| `invoice_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for invoice. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `order_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES order_header(order_id)` | NO | Foreign key referencing master agreement header (order_id). | Enforces transactional integrity between contract header terms and detailed line items. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `subtotal_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `vat_15_percent_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Standard 15% Value Added Tax (VAT) amount in SAR. | Mandatory statutory compliance with ZATCA electronic tax regulations for B2B transactions. |
| `total_invoice_amount_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `client_po_or_ses_number` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Saudi Aramco Service Entry Sheet (SES) approved document reference. | Client-approved proof of delivery; prerequisite for SAP billing and invoice release. |
| `payment_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for payment. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_sales_order_header.csv`
**Classification:** Transaction Table | **Columns:** 12

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `order_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction order_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `order_number` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the order number attribute. | Required for operational execution, workflow management, and reporting. |
| `client_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES client_master(client_id)` | NO | Foreign key reference to corporate client master. | Enables enterprise-wide client relationship tracking, credit risk governance, and billing continuity. |
| `client_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client name attribute. | Required for operational execution, workflow management, and reporting. |
| `project_site_id` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES project_site_master(project_site_id)` | NO | Foreign key referencing physical project site. | Tracks asset mobilization, site-level costing, and Saudi Aramco security gate clearance. |
| `order_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for order. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `delivery_due_date` | `DATE` | `ATTRIBUTE` | NO | Official calendar date for delivery due. | Maintains chronological audit trails, contractual duration limits, and warranty/shelf-life expiry. |
| `client_po_reference` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the client po reference attribute. | Required for operational execution, workflow management, and reporting. |
| `order_subtotal_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `vat_15_percent_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Standard 15% Value Added Tax (VAT) amount in SAR. | Mandatory statutory compliance with ZATCA electronic tax regulations for B2B transactions. |
| `order_total_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Gross final invoice/contract total in SAR including VAT. | Binding accounts receivable / payable financial amount for bank settlement and audit. |
| `order_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for order. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_sales_order_lines.csv`
**Classification:** Transaction Table | **Columns:** 9

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `order_line_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique surrogate primary key for this transaction line item. | Enables granular line-level pricing, batch allocation, and individual status tracking. |
| `order_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique primary key identifier for transaction order_id. | Mandatory relational unique identifier establishing master transaction record integrity. |
| `item_sku` | `VARCHAR(50)` | `FOREIGN KEY REFERENCES trading_product_master(item_sku)` | NO | Foreign key referencing product SKU in trading master. | Links order lines and warehouse inventory bins to catalog pricing and specs. |
| `item_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the item name attribute. | Required for operational execution, workflow management, and reporting. |
| `ordered_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (ordered_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `shipped_quantity` | `DECIMAL(14,2)` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (shipped_quantity). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `unit_selling_price_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Agreed commercial unit selling price or rental rate in SAR. | Contractual pricing baseline applied against delivered quantities or rental days. |
| `line_subtotal_sar` | `DECIMAL(18,2)` | `ATTRIBUTE` | NO | Net taxable subtotal amount in SAR before VAT. | Represents legitimate earned commercial revenue prior to statutory tax additions. |
| `line_status` | `VARCHAR(50)` | `ATTRIBUTE` | NO | Operational workflow lifecycle state for line. | Drives state-machine transitions (e.g. Draft -> Active -> Completed; In Stock -> Reorder). |

---

### Table: `trading_supplier_master.csv`
**Classification:** Master Table | **Columns:** 8

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `supplier_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique vendor code for industrial OEM manufacturers and distributors. | Primary Key managing procurement terms, purchase orders, and supplier scorecards. |
| `supplier_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the supplier name attribute. | Required for operational execution, workflow management, and reporting. |
| `brand_names` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the brand names attribute. | Required for operational execution, workflow management, and reporting. |
| `country_of_origin` | `INT` | `ATTRIBUTE` | NO | Quantitative numerical count or volume metric (country_of_origin). | Quantitative operational metric required for inventory balancing, progress valuation, or logistics. |
| `supplier_category` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the supplier category attribute. | Required for operational execution, workflow management, and reporting. |
| `payment_terms` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the payment terms attribute. | Required for operational execution, workflow management, and reporting. |
| `currency` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the currency attribute. | Required for operational execution, workflow management, and reporting. |
| `contact_email` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contact email attribute. | Required for operational execution, workflow management, and reporting. |

---

### Table: `trading_warehouse_master.csv`
**Classification:** Master Table | **Columns:** 8

| Column Name | Data Type | Key Type | Nullable | Functional Description | Why Column Exists (Business Rationale) |
|---|---|---|:---:|---|---|
| `warehouse_id` | `VARCHAR(50)` | `PRIMARY KEY` | NO | Unique facility code for central distribution warehouses. | Primary Key enabling bin/rack inventory allocation, transfer orders, and multi-facility logistics. |
| `warehouse_name` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the warehouse name attribute. | Required for operational execution, workflow management, and reporting. |
| `city` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the city attribute. | Required for operational execution, workflow management, and reporting. |
| `region` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the region attribute. | Required for operational execution, workflow management, and reporting. |
| `location_address` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the location address attribute. | Required for operational execution, workflow management, and reporting. |
| `storage_capacity_sqft` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the storage capacity sqft attribute. | Required for operational execution, workflow management, and reporting. |
| `warehouse_manager` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the warehouse manager attribute. | Required for operational execution, workflow management, and reporting. |
| `contact_phone` | `VARCHAR(255)` | `ATTRIBUTE` | NO | Stores the contact phone attribute. | Required for operational execution, workflow management, and reporting. |

---

