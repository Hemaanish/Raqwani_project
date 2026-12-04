ALTER TABLE `silver`.`medical_category_master_silver`
  ADD COLUMN `is_high_risk_sfda` TINYINT(1) NULL AFTER `sfda_classification`;

ALTER TABLE `silver`.`medical_service_catalog_silver`
  ADD COLUMN `includes_paramedic_crew` TINYINT(1) NULL AFTER `crew_included`;

ALTER TABLE `silver`.`medical_product_catalog_silver`
  ADD COLUMN `temp_min_celsius` DECIMAL(5,2) NULL AFTER `storage_condition`;
ALTER TABLE `silver`.`medical_product_catalog_silver`
  ADD COLUMN `temp_max_celsius` DECIMAL(5,2) NULL AFTER `temp_min_celsius`;
ALTER TABLE `silver`.`medical_product_catalog_silver`
  ADD COLUMN `is_cold_chain_required` TINYINT(1) NULL AFTER `temp_max_celsius`;
ALTER TABLE `silver`.`medical_product_catalog_silver`
  ADD COLUMN `gross_unit_margin_sar` DECIMAL(18,2) NULL AFTER `unit_price_sar`;
ALTER TABLE `silver`.`medical_product_catalog_silver`
  ADD COLUMN `needs_reorder` TINYINT(1) NULL AFTER `gross_unit_margin_sar`;
ALTER TABLE `silver`.`medical_product_catalog_silver`
  ADD COLUMN `uom_code` VARCHAR(20) NULL AFTER `unit_of_measure`;
ALTER TABLE `silver`.`medical_product_catalog_silver`
  ADD COLUMN `pack_conversion_qty` DECIMAL(14,2) NULL AFTER `uom_code`;
ALTER TABLE `silver`.`medical_product_catalog_silver`
  ADD COLUMN `base_unit_code` VARCHAR(20) NULL AFTER `pack_conversion_qty`;

ALTER TABLE `silver`.`medical_ambulance_clinic_fleet_silver`
  MODIFY COLUMN `daily_rate_sar` DECIMAL(12,2) NOT NULL,
  MODIFY COLUMN `monthly_rate_sar` DECIMAL(12,2) NOT NULL;
ALTER TABLE `silver`.`medical_ambulance_clinic_fleet_silver`
  ADD COLUMN `is_jhah_certified` TINYINT(1) NULL AFTER `compliance_rating`;
ALTER TABLE `silver`.`medical_ambulance_clinic_fleet_silver`
  ADD COLUMN `asset_age_years` INT NULL AFTER `is_jhah_certified`;

ALTER TABLE `silver`.`medical_batch_inventory_silver`
  ADD COLUMN `days_to_expiry` INT NULL AFTER `expiry_date`;
ALTER TABLE `silver`.`medical_batch_inventory_silver`
  ADD COLUMN `batch_fefo_status` VARCHAR(50) NULL AFTER `days_to_expiry`;
ALTER TABLE `silver`.`medical_batch_inventory_silver`
  ADD COLUMN `is_batch_quarantined` TINYINT(1) NULL AFTER `batch_fefo_status`;
ALTER TABLE `silver`.`medical_batch_inventory_silver`
  ADD COLUMN `temp_excursion_flag` TINYINT(1) NULL AFTER `is_batch_quarantined`;

ALTER TABLE `silver`.`medical_contract_header_silver`
  ADD COLUMN `contract_duration_days` INT NULL AFTER `end_date`;

ALTER TABLE `silver`.`medical_order_and_deployment_lines_silver`
  MODIFY COLUMN `unit_rate_sar` DECIMAL(14,2) NOT NULL,
  MODIFY COLUMN `line_total_sar` DECIMAL(14,2) NOT NULL;
ALTER TABLE `silver`.`medical_order_and_deployment_lines_silver`
  ADD COLUMN `medical_unit_id_fk` VARCHAR(255) NULL AFTER `reference_id`;
ALTER TABLE `silver`.`medical_order_and_deployment_lines_silver`
  ADD COLUMN `product_id_fk` VARCHAR(255) NULL AFTER `medical_unit_id_fk`;
ALTER TABLE `silver`.`medical_order_and_deployment_lines_silver`
  ADD COLUMN `estimated_cogs_sar` DECIMAL(18,2) NULL AFTER `line_total_sar`;
ALTER TABLE `silver`.`medical_order_and_deployment_lines_silver`
  ADD COLUMN `gross_profit_sar` DECIMAL(18,2) NULL AFTER `estimated_cogs_sar`;
ALTER TABLE `silver`.`medical_order_and_deployment_lines_silver`
  ADD COLUMN `uom_code` VARCHAR(20) NULL AFTER `unit_of_measure`;
ALTER TABLE `silver`.`medical_order_and_deployment_lines_silver`
  ADD COLUMN `pack_conversion_qty` DECIMAL(14,2) NULL AFTER `uom_code`;
ALTER TABLE `silver`.`medical_order_and_deployment_lines_silver`
  ADD COLUMN `base_unit_code` VARCHAR(20) NULL AFTER `pack_conversion_qty`;

ALTER TABLE `silver`.`medical_biomedical_service_log_silver`
  ADD COLUMN `days_until_next_calibration` INT NULL AFTER `next_calibration_due`;
ALTER TABLE `silver`.`medical_biomedical_service_log_silver`
  ADD COLUMN `is_calibration_sla_valid` TINYINT(1) NULL AFTER `days_until_next_calibration`;
ALTER TABLE `silver`.`medical_biomedical_service_log_silver`
  ADD COLUMN `biomedical_engineer_designation` VARCHAR(100) NULL AFTER `biomedical_engineer_name`;

ALTER TABLE `silver`.`medical_dispatch_delivery_note_silver`
  ADD COLUMN `logged_transit_temp_celsius` DECIMAL(5,2) NULL AFTER `temperature_datalogger_check`;
ALTER TABLE `silver`.`medical_dispatch_delivery_note_silver`
  ADD COLUMN `temperature_datalogger_status` VARCHAR(255) NULL AFTER `logged_transit_temp_celsius`;
ALTER TABLE `silver`.`medical_dispatch_delivery_note_silver`
  ADD COLUMN `is_cold_chain_shipment` TINYINT(1) NULL AFTER `temperature_datalogger_status`;
ALTER TABLE `silver`.`medical_dispatch_delivery_note_silver`
  ADD COLUMN `is_temp_compliant` TINYINT(1) NULL AFTER `is_cold_chain_shipment`;

ALTER TABLE `silver`.`medical_sales_invoice_silver`
  ADD COLUMN `expected_vat_15_sar` DECIMAL(18,2) NULL AFTER `vat_15_percent_sar`;
ALTER TABLE `silver`.`medical_sales_invoice_silver`
  ADD COLUMN `vat_variance_sar` DECIMAL(18,2) NULL AFTER `expected_vat_15_sar`;
ALTER TABLE `silver`.`medical_sales_invoice_silver`
  ADD COLUMN `is_paid` TINYINT(1) NULL AFTER `payment_status`;
