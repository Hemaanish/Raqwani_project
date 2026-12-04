CREATE TABLE IF NOT EXISTS `silver`.`trading_category_master_silver` (
  `category_id` VARCHAR(50) NOT NULL,
  `category_name` VARCHAR(255) NOT NULL,
  `tagline` VARCHAR(255) NOT NULL,
  `description` VARCHAR(255) NOT NULL,
  `target_industry` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`trading_supplier_master_silver` (
  `supplier_id` VARCHAR(50) NOT NULL,
  `supplier_name` VARCHAR(255) NOT NULL,
  `brand_names` VARCHAR(255) NOT NULL,
  `country_of_origin` INT NOT NULL,
  `supplier_category` VARCHAR(255) NOT NULL,
  `payment_terms` VARCHAR(255) NOT NULL,
  `currency` VARCHAR(255) NOT NULL,
  `contact_email` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`supplier_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`trading_warehouse_master_silver` (
  `warehouse_id` VARCHAR(50) NOT NULL,
  `warehouse_name` VARCHAR(255) NOT NULL,
  `city` VARCHAR(255) NOT NULL,
  `region` VARCHAR(255) NOT NULL,
  `location_address` VARCHAR(255) NOT NULL,
  `storage_capacity_sqft` VARCHAR(255) NOT NULL,
  `warehouse_manager` VARCHAR(255) NOT NULL,
  `contact_phone` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`warehouse_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`trading_product_master_silver` (
  `item_sku` VARCHAR(50) NOT NULL,
  `category_id` VARCHAR(50) NOT NULL,
  `preferred_supplier_id` VARCHAR(255) NOT NULL,
  `item_name` VARCHAR(255) NOT NULL,
  `brand_make` VARCHAR(255) NOT NULL,
  `model_part_number` VARCHAR(255) NOT NULL,
  `unit_of_measure` VARCHAR(255) NOT NULL,
  `unit_cost_sar` DECIMAL(18,2) NOT NULL,
  `unit_selling_price_sar` DECIMAL(18,2) NOT NULL,
  `quantity_on_hand` DECIMAL(14,2) NOT NULL,
  `quantity_allocated` DECIMAL(14,2) NOT NULL,
  `quantity_available` DECIMAL(14,2) NOT NULL,
  `quantity_sold_ytd` DECIMAL(14,2) NOT NULL,
  `total_sales_value_sar` DECIMAL(18,2) NOT NULL,
  `reorder_level_qty` DECIMAL(14,2) NOT NULL,
  `safety_stock_qty` DECIMAL(14,2) NOT NULL,
  `stock_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`item_sku`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`trading_purchase_order_header_silver` (
  `po_id` VARCHAR(50) NOT NULL,
  `po_number` VARCHAR(255) NOT NULL,
  `supplier_id` VARCHAR(255) NOT NULL,
  `supplier_name` VARCHAR(255) NOT NULL,
  `target_warehouse_id` VARCHAR(50) NOT NULL,
  `po_date` DATE NOT NULL,
  `delivery_date` DATE NOT NULL,
  `po_total_amount_sar` DECIMAL(18,2) NOT NULL,
  `po_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`po_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`trading_purchase_order_lines_silver` (
  `po_line_id` VARCHAR(50) NOT NULL,
  `po_id` VARCHAR(50) NOT NULL,
  `item_sku` VARCHAR(50) NOT NULL,
  `item_name` VARCHAR(255) NOT NULL,
  `ordered_quantity` DECIMAL(14,2) NOT NULL,
  `received_quantity` DECIMAL(14,2) NOT NULL,
  `unit_cost_sar` DECIMAL(18,2) NOT NULL,
  `line_total_sar` DECIMAL(18,2) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`po_line_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`trading_inventory_by_warehouse_silver` (
  `inventory_id` VARCHAR(255) NOT NULL,
  `warehouse_id` VARCHAR(50) NOT NULL,
  `item_sku` VARCHAR(50) NOT NULL,
  `bin_rack_location` VARCHAR(255) NOT NULL,
  `quantity_on_hand` DECIMAL(14,2) NOT NULL,
  `quantity_allocated` DECIMAL(14,2) NOT NULL,
  `quantity_available` DECIMAL(14,2) NOT NULL,
  `last_stock_count_date` INT NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`inventory_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`trading_sales_order_header_silver` (
  `order_id` VARCHAR(50) NOT NULL,
  `order_number` VARCHAR(255) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `project_site_id` VARCHAR(50) NOT NULL,
  `order_date` DATE NOT NULL,
  `delivery_due_date` DATE NOT NULL,
  `client_po_reference` VARCHAR(255) NOT NULL,
  `order_subtotal_sar` DECIMAL(18,2) NOT NULL,
  `vat_15_percent_sar` DECIMAL(18,2) NOT NULL,
  `order_total_sar` DECIMAL(18,2) NOT NULL,
  `order_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`order_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`trading_sales_order_lines_silver` (
  `order_line_id` VARCHAR(50) NOT NULL,
  `order_id` VARCHAR(50) NOT NULL,
  `item_sku` VARCHAR(50) NOT NULL,
  `item_name` VARCHAR(255) NOT NULL,
  `ordered_quantity` DECIMAL(14,2) NOT NULL,
  `shipped_quantity` DECIMAL(14,2) NOT NULL,
  `unit_selling_price_sar` DECIMAL(18,2) NOT NULL,
  `line_subtotal_sar` DECIMAL(18,2) NOT NULL,
  `line_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`order_line_id`, `order_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`trading_delivery_note_silver` (
  `delivery_note_id` VARCHAR(50) NOT NULL,
  `delivery_note_number` VARCHAR(255) NOT NULL,
  `order_id` VARCHAR(50) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `destination_project_site_id` VARCHAR(50) NOT NULL,
  `dispatch_warehouse_id` VARCHAR(50) NOT NULL,
  `delivery_date` DATE NOT NULL,
  `transport_vehicle_plate` VARCHAR(255) NOT NULL,
  `driver_name` VARCHAR(255) NOT NULL,
  `received_by_representative` VARCHAR(255) NOT NULL,
  `delivery_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`delivery_note_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`trading_sales_invoice_silver` (
  `invoice_id` VARCHAR(50) NOT NULL,
  `invoice_number` VARCHAR(255) NOT NULL,
  `invoice_date` DATE NOT NULL,
  `order_id` VARCHAR(50) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `project_site_id` VARCHAR(50) NOT NULL,
  `subtotal_amount_sar` DECIMAL(18,2) NOT NULL,
  `vat_15_percent_sar` DECIMAL(18,2) NOT NULL,
  `total_invoice_amount_sar` DECIMAL(18,2) NOT NULL,
  `client_po_or_ses_number` VARCHAR(50) NOT NULL,
  `payment_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`invoice_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
