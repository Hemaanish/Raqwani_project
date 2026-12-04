ALTER TABLE `silver`.`fabrication_pipe_spool_tracking_lines_silver`
  MODIFY COLUMN `total_weld_joints` INT NOT NULL,
  MODIFY COLUMN `hydrostatic_test_pressure_bar` DECIMAL(10,2) NOT NULL;
