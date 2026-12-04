ALTER TABLE `silver`.`fabrication_pipe_spool_bom_component_lines_silver`
  MODIFY COLUMN `component_quantity` DECIMAL(14,2) NULL,
  MODIFY COLUMN `unit_cost_sar` DECIMAL(18,2) NULL,
  MODIFY COLUMN `extended_cost_sar` DECIMAL(18,2) NULL;
