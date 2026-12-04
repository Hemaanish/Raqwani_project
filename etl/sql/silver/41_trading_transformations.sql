-- Trading derived fields and corrections for data-dictionary type errors.
ALTER TABLE `silver`.`client_master_silver`
  ADD COLUMN `is_vat_excel_truncated` TINYINT(1) NULL AFTER `is_active`;

ALTER TABLE `silver`.`project_site_master_silver`
  ADD COLUMN `latitude` DECIMAL(9,6) NULL AFTER `gps_coordinates`;
ALTER TABLE `silver`.`project_site_master_silver`
  ADD COLUMN `longitude` DECIMAL(9,6) NULL AFTER `latitude`;

ALTER TABLE `silver`.`trading_product_master_silver`
  ADD COLUMN `uom_code` VARCHAR(16) NULL AFTER `unit_of_measure`;

ALTER TABLE `silver`.`trading_warehouse_master_silver`
  ADD COLUMN `warehouse_manager_designation` VARCHAR(100) NULL AFTER `warehouse_manager`;
ALTER TABLE `silver`.`trading_warehouse_master_silver`
  ADD COLUMN `warehouse_manager_name` VARCHAR(255) NULL AFTER `warehouse_manager_designation`;
ALTER TABLE `silver`.`trading_warehouse_master_silver`
  DROP COLUMN `warehouse_manager`;

-- Existing rows predate this derived flag; initialize them before making it required.
UPDATE `silver`.`client_master_silver`
SET `is_vat_excel_truncated` = 0
WHERE `is_vat_excel_truncated` IS NULL;
ALTER TABLE `silver`.`client_master_silver`
  MODIFY COLUMN `is_vat_excel_truncated` TINYINT(1) NOT NULL DEFAULT 0;

ALTER TABLE `silver`.`trading_supplier_master_silver`
  MODIFY COLUMN `country_of_origin` VARCHAR(255) NOT NULL;
ALTER TABLE `silver`.`trading_warehouse_master_silver`
  MODIFY COLUMN `storage_capacity_sqft` INT NOT NULL;
ALTER TABLE `silver`.`trading_inventory_by_warehouse_silver`
  MODIFY COLUMN `last_stock_count_date` DATE NOT NULL;

-- Align Silver numeric precision and whole-count quantity rules with Trading mappings.
ALTER TABLE `silver`.`trading_product_master_silver`
  MODIFY COLUMN `unit_cost_sar` DECIMAL(12,2) NOT NULL,
  MODIFY COLUMN `unit_selling_price_sar` DECIMAL(12,2) NOT NULL,
  MODIFY COLUMN `total_sales_value_sar` DECIMAL(14,2) NOT NULL,
  MODIFY COLUMN `quantity_on_hand` INT NOT NULL,
  MODIFY COLUMN `quantity_allocated` INT NOT NULL,
  MODIFY COLUMN `quantity_available` INT NOT NULL,
  MODIFY COLUMN `quantity_sold_ytd` INT NOT NULL,
  MODIFY COLUMN `reorder_level_qty` INT NOT NULL,
  MODIFY COLUMN `safety_stock_qty` INT NOT NULL;

ALTER TABLE `silver`.`trading_inventory_by_warehouse_silver`
  MODIFY COLUMN `quantity_on_hand` INT NOT NULL,
  MODIFY COLUMN `quantity_allocated` INT NOT NULL,
  MODIFY COLUMN `quantity_available` INT NOT NULL;

ALTER TABLE `silver`.`trading_purchase_order_header_silver`
  MODIFY COLUMN `po_total_amount_sar` DECIMAL(14,2) NOT NULL;
ALTER TABLE `silver`.`trading_purchase_order_lines_silver`
  MODIFY COLUMN `ordered_quantity` INT NOT NULL,
  MODIFY COLUMN `received_quantity` INT NOT NULL,
  MODIFY COLUMN `unit_cost_sar` DECIMAL(14,2) NOT NULL,
  MODIFY COLUMN `line_total_sar` DECIMAL(14,2) NOT NULL;

ALTER TABLE `silver`.`trading_sales_order_header_silver`
  MODIFY COLUMN `order_subtotal_sar` DECIMAL(14,2) NOT NULL,
  MODIFY COLUMN `vat_15_percent_sar` DECIMAL(14,2) NOT NULL,
  MODIFY COLUMN `order_total_sar` DECIMAL(14,2) NOT NULL;
ALTER TABLE `silver`.`trading_sales_order_lines_silver`
  MODIFY COLUMN `ordered_quantity` INT NOT NULL,
  MODIFY COLUMN `shipped_quantity` INT NOT NULL,
  MODIFY COLUMN `unit_selling_price_sar` DECIMAL(14,2) NOT NULL,
  MODIFY COLUMN `line_subtotal_sar` DECIMAL(14,2) NOT NULL;
ALTER TABLE `silver`.`trading_sales_invoice_silver`
  MODIFY COLUMN `subtotal_amount_sar` DECIMAL(14,2) NOT NULL,
  MODIFY COLUMN `vat_15_percent_sar` DECIMAL(14,2) NOT NULL,
  MODIFY COLUMN `total_invoice_amount_sar` DECIMAL(14,2) NOT NULL;
