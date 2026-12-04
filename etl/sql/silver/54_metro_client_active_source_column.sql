-- Remove the raw-value helper; is_active itself stores the standardized 1/0 flag.
ALTER TABLE `silver`.`client_master_silver` DROP COLUMN `is_active_source`;
