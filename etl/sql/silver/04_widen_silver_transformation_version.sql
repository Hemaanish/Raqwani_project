ALTER TABLE `silver_stagging`.`etl_silver_load_state`
  MODIFY COLUMN `transformation_version` VARCHAR(64) NOT NULL;
