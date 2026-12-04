-- Replace the raw shared site manager field with its designation and clean name.
ALTER TABLE `silver`.`project_site_master_silver`
  ADD COLUMN `project_lead_manager_designation` VARCHAR(100) NULL AFTER `project_lead_manager`;
ALTER TABLE `silver`.`project_site_master_silver`
  ADD COLUMN `project_lead_manager_name` VARCHAR(255) NULL AFTER `project_lead_manager_designation`;
ALTER TABLE `silver`.`project_site_master_silver`
  DROP COLUMN `project_lead_manager_clean_name`;
ALTER TABLE `silver`.`project_site_master_silver`
  DROP COLUMN `project_lead_manager`;
