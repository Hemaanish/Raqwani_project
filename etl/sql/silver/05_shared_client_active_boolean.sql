-- Shared client activity flag is stored as a normalized 0/1 value.
UPDATE `silver`.`client_master_silver`
SET `is_active` = CASE LOWER(TRIM(CAST(`is_active` AS CHAR)))
  WHEN '1' THEN 1 WHEN 'true' THEN 1 WHEN 't' THEN 1 WHEN 'yes' THEN 1 WHEN 'y' THEN 1 WHEN 'active' THEN 1
  WHEN '0' THEN 0 WHEN 'false' THEN 0 WHEN 'f' THEN 0 WHEN 'no' THEN 0 WHEN 'n' THEN 0 WHEN 'inactive' THEN 0
  ELSE NULL
END;
ALTER TABLE `silver`.`client_master_silver`
  MODIFY COLUMN `is_active` TINYINT(1) NULL;
