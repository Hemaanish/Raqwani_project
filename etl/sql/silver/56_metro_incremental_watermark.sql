-- Persist the committed Bronze watermark and fixed per-run high-water mark.
ALTER TABLE `silver_stagging`.`etl_silver_load_state`
  ADD COLUMN `load_mode` VARCHAR(16) NOT NULL DEFAULT 'FULL_SCAN';
ALTER TABLE `silver_stagging`.`etl_silver_load_state`
  ADD COLUMN `last_successful_ingested_at` DATETIME(6) NULL;
ALTER TABLE `silver_stagging`.`etl_silver_load_state`
  ADD COLUMN `last_successful_load_id` CHAR(36) NULL;
ALTER TABLE `silver_stagging`.`etl_silver_load_state`
  ADD COLUMN `active_run_ingested_at` DATETIME(6) NULL;
ALTER TABLE `silver_stagging`.`etl_silver_load_state`
  ADD COLUMN `active_run_load_id` CHAR(36) NULL;
