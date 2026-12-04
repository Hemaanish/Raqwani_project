-- Metro-derived fields and type alignment. New columns are nullable for safe migration.

ALTER TABLE `silver`.`client_master_silver` ADD COLUMN `payment_terms_days` INT NULL;
UPDATE `silver`.`client_master_silver`
SET `is_active` = CASE LOWER(TRIM(CAST(`is_active` AS CHAR)))
  WHEN 'true' THEN 1 WHEN 't' THEN 1 WHEN 'yes' THEN 1 WHEN 'y' THEN 1 WHEN '1' THEN 1 WHEN 'active' THEN 1
  WHEN 'false' THEN 0 WHEN 'f' THEN 0 WHEN 'no' THEN 0 WHEN 'n' THEN 0 WHEN '0' THEN 0 WHEN 'inactive' THEN 0
  ELSE NULL END;
ALTER TABLE `silver`.`client_master_silver` MODIFY COLUMN `is_active` TINYINT(1) NULL;

ALTER TABLE `silver`.`project_site_master_silver` ADD COLUMN `latitude` DECIMAL(10,6) NULL;
ALTER TABLE `silver`.`project_site_master_silver` ADD COLUMN `longitude` DECIMAL(10,6) NULL;
ALTER TABLE `silver`.`project_site_master_silver` ADD COLUMN `project_lead_manager_designation` VARCHAR(100) NULL;
ALTER TABLE `silver`.`project_site_master_silver` ADD COLUMN `project_lead_manager_name` VARCHAR(255) NULL;

ALTER TABLE `silver`.`metro_boq_bill_of_quantities_master_silver` ADD COLUMN `pack_conversion_qty` DECIMAL(14,2) NULL;
ALTER TABLE `silver`.`metro_boq_bill_of_quantities_master_silver` ADD COLUMN `base_unit_code` VARCHAR(20) NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `pack_conversion_qty` DECIMAL(14,2) NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `base_unit_code` VARCHAR(20) NULL;
ALTER TABLE `silver`.`metro_material_site_delivery_note_silver` ADD COLUMN `pack_conversion_qty` DECIMAL(14,2) NULL;
ALTER TABLE `silver`.`metro_material_site_delivery_note_silver` ADD COLUMN `base_unit_code` VARCHAR(20) NULL;

ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `gross_unit_margin_sar` DECIMAL(18,2) NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `needs_reorder` TINYINT(1) NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` MODIFY COLUMN `quantity_on_hand` DECIMAL(14,2) NOT NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` MODIFY COLUMN `quantity_allocated` DECIMAL(14,2) NOT NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` MODIFY COLUMN `quantity_available` DECIMAL(14,2) NOT NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` MODIFY COLUMN `quantity_consumed_ytd` DECIMAL(14,2) NOT NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` MODIFY COLUMN `reorder_level_qty` DECIMAL(14,2) NOT NULL;

ALTER TABLE `silver`.`metro_skilled_manpower_master_silver` ADD COLUMN `designation` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_skilled_manpower_master_silver` ADD COLUMN `clean_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_skilled_manpower_master_silver` ADD COLUMN `annual_payroll_sar` DECIMAL(18,2) NULL;

ALTER TABLE `silver`.`metro_prime_contract_header_silver` ADD COLUMN `contract_duration_days` INT NULL;
ALTER TABLE `silver`.`metro_prime_contract_header_silver` ADD COLUMN `expected_performance_bond_10pct` DECIMAL(18,2) NULL;

ALTER TABLE `silver`.`metro_progress_measurement_lines_silver` ADD COLUMN `remaining_boq_quantity` DECIMAL(14,2) NULL;
ALTER TABLE `silver`.`metro_progress_measurement_lines_silver` ADD COLUMN `is_over_boq_ceiling` TINYINT(1) NULL;

ALTER TABLE `silver`.`metro_material_site_delivery_note_silver` ADD COLUMN `is_mill_cert_verified` TINYINT(1) NULL;
ALTER TABLE `silver`.`metro_site_inspection_request_qa_log_silver` ADD COLUMN `lead_consultant_designation` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_site_inspection_request_qa_log_silver` ADD COLUMN `lead_consultant_clean_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_site_inspection_request_qa_log_silver` ADD COLUMN `is_wir_approved` TINYINT(1) NULL;

ALTER TABLE `silver`.`metro_interim_payment_certificate_invoice_silver` ADD COLUMN `expected_retention_sar` DECIMAL(18,2) NULL;
ALTER TABLE `silver`.`metro_interim_payment_certificate_invoice_silver` ADD COLUMN `expected_vat_15_sar` DECIMAL(18,2) NULL;
ALTER TABLE `silver`.`metro_interim_payment_certificate_invoice_silver` ADD COLUMN `vat_variance_sar` DECIMAL(18,2) NULL;
ALTER TABLE `silver`.`metro_interim_payment_certificate_invoice_silver` ADD COLUMN `is_paid` TINYINT(1) NULL;
