UPDATE `silver`.`client_master_silver`
SET `is_active` = CASE LOWER(TRIM(CAST(`is_active` AS CHAR)))
  WHEN 'true' THEN '1' WHEN 't' THEN '1' WHEN 'yes' THEN '1' WHEN 'y' THEN '1' WHEN '1' THEN '1'
  WHEN 'false' THEN '0' WHEN 'f' THEN '0' WHEN 'no' THEN '0' WHEN 'n' THEN '0' WHEN '0' THEN '0'
  ELSE '0' END;
ALTER TABLE `silver`.`client_master_silver`
  ADD COLUMN `payment_terms_days` INT NULL AFTER `payment_terms`;
ALTER TABLE `silver`.`client_master_silver`
  MODIFY COLUMN `is_active` TINYINT(1) NOT NULL;

ALTER TABLE `silver`.`project_site_master_silver`
  ADD COLUMN `latitude` DECIMAL(10,6) NULL AFTER `gps_coordinates`;
ALTER TABLE `silver`.`project_site_master_silver`
  ADD COLUMN `longitude` DECIMAL(10,6) NULL AFTER `latitude`;
ALTER TABLE `silver`.`project_site_master_silver`
  MODIFY COLUMN `latitude` DECIMAL(10,6) NULL,
  MODIFY COLUMN `longitude` DECIMAL(10,6) NULL;

UPDATE `silver`.`rental_equipment_category_master_silver`
SET `has_subtypes` = CASE LOWER(TRIM(CAST(`has_subtypes` AS CHAR)))
  WHEN 'true' THEN '1' WHEN 't' THEN '1' WHEN 'yes' THEN '1' WHEN 'y' THEN '1' WHEN '1' THEN '1'
  WHEN 'false' THEN '0' WHEN 'f' THEN '0' WHEN 'no' THEN '0' WHEN 'n' THEN '0' WHEN '0' THEN '0'
  ELSE '0' END;
ALTER TABLE `silver`.`rental_equipment_category_master_silver`
  ADD COLUMN `is_aramco_cert_required` TINYINT(1) NULL AFTER `has_subtypes`;
ALTER TABLE `silver`.`rental_equipment_category_master_silver`
  MODIFY COLUMN `has_subtypes` TINYINT(1) NOT NULL,
  MODIFY COLUMN `is_aramco_cert_required` TINYINT(1) NULL;

ALTER TABLE `silver`.`rental_yard_location_master_silver`
  MODIFY COLUMN `capacity_sqm` DECIMAL(12,2) NOT NULL;

ALTER TABLE `silver`.`rental_equipment_operator_master_silver`
  MODIFY COLUMN `national_iqama_id` VARCHAR(10) NOT NULL,
  ADD COLUMN `is_cert_valid` TINYINT(1) NULL AFTER `status`;

ALTER TABLE `silver`.`rental_equipment_fleet_master_silver`
  MODIFY COLUMN `capacity_value` DECIMAL(12,2) NOT NULL,
  MODIFY COLUMN `year_of_manufacture` INT NOT NULL,
  MODIFY COLUMN `aramco_sticker_expiry` DATE NOT NULL,
  MODIFY COLUMN `third_party_cert_expiry` DATE NOT NULL,
  ADD COLUMN `is_site_ready` TINYINT(1) NULL AFTER `availability_status`;
ALTER TABLE `silver`.`rental_equipment_fleet_master_silver`
  ADD COLUMN `capacity_unit_code` VARCHAR(20) NULL AFTER `capacity_unit`;
ALTER TABLE `silver`.`rental_equipment_fleet_master_silver`
  ADD COLUMN `capacity_unit_qualifier` VARCHAR(50) NULL AFTER `capacity_unit_code`;

UPDATE `silver`.`rental_daily_equipment_timesheet_silver`
SET `client_supervisor_sign_off` = CASE LOWER(TRIM(CAST(`client_supervisor_sign_off` AS CHAR)))
  WHEN 'true' THEN '1' WHEN 't' THEN '1' WHEN 'yes' THEN '1' WHEN 'y' THEN '1' WHEN '1' THEN '1'
  WHEN 'false' THEN '0' WHEN 'f' THEN '0' WHEN 'no' THEN '0' WHEN 'n' THEN '0' WHEN '0' THEN '0'
  ELSE '0' END;
ALTER TABLE `silver`.`rental_daily_equipment_timesheet_silver`
  DROP PRIMARY KEY,
  ADD PRIMARY KEY (`timesheet_id`),
  MODIFY COLUMN `client_supervisor_sign_off` TINYINT(1) NOT NULL,
  ADD COLUMN `permit_issuer` VARCHAR(50) NULL AFTER `client_work_permit_number`;
ALTER TABLE `silver`.`rental_daily_equipment_timesheet_silver`
  ADD COLUMN `permit_site_code` VARCHAR(50) NULL AFTER `permit_issuer`;
ALTER TABLE `silver`.`rental_daily_equipment_timesheet_silver`
  ADD COLUMN `permit_type` VARCHAR(50) NULL AFTER `permit_site_code`;
ALTER TABLE `silver`.`rental_daily_equipment_timesheet_silver`
  ADD COLUMN `permit_seq` VARCHAR(50) NULL AFTER `permit_type`;
ALTER TABLE `silver`.`rental_daily_equipment_timesheet_silver`
  ADD COLUMN `idle_creep_hours` DECIMAL(10,2) NULL AFTER `permit_seq`;

ALTER TABLE `silver`.`rental_billing_invoice_silver`
  ADD COLUMN `vat_variance_sar` DECIMAL(18,2) NULL AFTER `total_invoice_amount_sar`;
ALTER TABLE `silver`.`rental_billing_invoice_silver`
  ADD COLUMN `tax_audit_status` VARCHAR(50) NULL AFTER `vat_variance_sar`;
