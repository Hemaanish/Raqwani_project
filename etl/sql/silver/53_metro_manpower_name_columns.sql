-- Metro manpower uses designation plus the cleaned full_name column.
-- Backfill full_name from the previous clean_name output, then remove that redundant column.
UPDATE `silver`.`metro_skilled_manpower_master_silver`
SET `full_name` = `clean_name`
WHERE `clean_name` IS NOT NULL;

ALTER TABLE `silver`.`metro_skilled_manpower_master_silver` DROP COLUMN `clean_name`;
ALTER TABLE `silver`.`metro_skilled_manpower_master_silver`
  MODIFY COLUMN `designation` VARCHAR(100) NULL AFTER `full_name`;
ALTER TABLE `silver`.`metro_skilled_manpower_master_silver`
  MODIFY COLUMN `annual_payroll_sar` DECIMAL(18,2) NULL AFTER `monthly_payroll_sar`;
