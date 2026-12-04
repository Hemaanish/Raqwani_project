-- Keep pre-existing Ecotech Silver tables aligned with the Ecotech table DDL.
-- These MODIFY operations are safe to reapply during Silver initialization.
ALTER TABLE `silver`.`ecotech_cleanliness_standard_master_silver`
  MODIFY COLUMN `particle_count_range_per_100ml` VARCHAR(512) NOT NULL;

ALTER TABLE `silver`.`ecotech_turnaround_project_master_silver`
  MODIFY COLUMN `execution_year` INT NOT NULL;

ALTER TABLE `silver`.`ecotech_service_execution_job_lines_silver`
  MODIFY COLUMN `system_volume_liters` DECIMAL(12,2) NOT NULL;
