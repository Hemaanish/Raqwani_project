CREATE TABLE IF NOT EXISTS `silver`.`ecotech_service_discipline_master_silver` (
  `discipline_code` VARCHAR(50) NOT NULL,
  `discipline_name` VARCHAR(255) NOT NULL,
  `service_category` VARCHAR(255) NOT NULL,
  `governing_standard` VARCHAR(255) NOT NULL,
  `execution_methodology` VARCHAR(255) NOT NULL,
  `typical_applications` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`discipline_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`ecotech_cleanliness_standard_master_silver` (
  `standard_code` VARCHAR(255) NOT NULL,
  `standard_family` VARCHAR(255) NOT NULL,
  `cleanliness_level` VARCHAR(255) NOT NULL,
  `particle_count_range_per_100ml` INT NOT NULL,
  `equivalent_iso_4406` VARCHAR(255) NOT NULL,
  `application_domain` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`standard_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`ecotech_chemical_and_pigging_catalog_silver` (
  `item_id` VARCHAR(255) NOT NULL,
  `item_category` VARCHAR(255) NOT NULL,
  `item_name` VARCHAR(255) NOT NULL,
  `technical_grade_or_spec` VARCHAR(255) NOT NULL,
  `un_hazmat_code` VARCHAR(255) NOT NULL,
  `unit_of_measure` VARCHAR(255) NOT NULL,
  `unit_cost_sar` DECIMAL(18,2) NOT NULL,
  `unit_price_sar` DECIMAL(18,2) NOT NULL,
  `quantity_on_hand` DECIMAL(14,2) NOT NULL,
  `quantity_allocated` DECIMAL(14,2) NOT NULL,
  `quantity_available` DECIMAL(14,2) NOT NULL,
  `quantity_consumed_ytd` DECIMAL(14,2) NOT NULL,
  `reorder_level_qty` DECIMAL(14,2) NOT NULL,
  `stock_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`item_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`ecotech_specialized_fleet_master_silver` (
  `equipment_id` VARCHAR(50) NOT NULL,
  `discipline_code` VARCHAR(255) NOT NULL,
  `equipment_name` VARCHAR(255) NOT NULL,
  `make_model` VARCHAR(255) NOT NULL,
  `rated_capacity_and_spec` VARCHAR(255) NOT NULL,
  `power_rating_and_atex` VARCHAR(255) NOT NULL,
  `year_commissioned` VARCHAR(255) NOT NULL,
  `depot_id` VARCHAR(255) NOT NULL,
  `depot_name` VARCHAR(255) NOT NULL,
  `rental_status` VARCHAR(50) NOT NULL,
  `daily_rate_sar` DECIMAL(18,2) NOT NULL,
  `monthly_rate_sar` DECIMAL(18,2) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`equipment_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`ecotech_turnaround_project_master_silver` (
  `project_id` VARCHAR(255) NOT NULL,
  `project_name` VARCHAR(255) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `location` VARCHAR(255) NOT NULL,
  `turnaround_scope` VARCHAR(255) NOT NULL,
  `execution_year` VARCHAR(255) NOT NULL,
  `lead_contractor` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`ecotech_work_order_header_silver` (
  `work_order_id` VARCHAR(50) NOT NULL,
  `work_order_number` VARCHAR(255) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `turnaround_project_id` VARCHAR(255) NOT NULL,
  `turnaround_project_name` VARCHAR(255) NOT NULL,
  `plant_unit_area` VARCHAR(255) NOT NULL,
  `primary_discipline_code` VARCHAR(255) NOT NULL,
  `service_scope_title` VARCHAR(255) NOT NULL,
  `assigned_project_site_id` VARCHAR(50) NOT NULL,
  `assigned_project_site_name` VARCHAR(255) NOT NULL,
  `start_date` DATE NOT NULL,
  `end_date` DATE NOT NULL,
  `total_contract_value_sar` DECIMAL(18,2) NOT NULL,
  `work_order_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`work_order_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`ecotech_service_execution_job_lines_silver` (
  `job_line_id` VARCHAR(50) NOT NULL,
  `work_order_id` VARCHAR(50) NOT NULL,
  `circuit_loop_tag` VARCHAR(255) NOT NULL,
  `circuit_description` VARCHAR(255) NOT NULL,
  `system_volume_liters` VARCHAR(255) NOT NULL,
  `reynolds_number_achieved` INT NOT NULL,
  `circulation_temperature_celsius` DECIMAL(5,2) NOT NULL,
  `flushing_duration_hours` DECIMAL(10,2) NOT NULL,
  `chemical_dosage_or_flushing_medium` VARCHAR(255) NOT NULL,
  `pre_cleaning_condition` VARCHAR(255) NOT NULL,
  `target_cleanliness_spec` VARCHAR(255) NOT NULL,
  `achieved_cleanliness_level` VARCHAR(255) NOT NULL,
  `circuit_status` VARCHAR(50) NOT NULL,
  `target_cleanliness_standard_code` VARCHAR(255) NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`job_line_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`ecotech_job_chemical_consumption_lines_silver` (
  `consumption_line_id` VARCHAR(255) NOT NULL,
  `job_line_id` VARCHAR(255) NOT NULL,
  `item_id` VARCHAR(255) NOT NULL,
  `chemical_name` VARCHAR(255) NOT NULL,
  `dosage_quantity_liters_or_kg` DECIMAL(14,2) NOT NULL,
  `unit_cost_sar` DECIMAL(18,2) NOT NULL,
  `total_chemical_cost_sar` DECIMAL(18,2) NOT NULL,
  `injection_stage` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`consumption_line_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`ecotech_equipment_mobilization_note_silver` (
  `mobilization_note_id` VARCHAR(50) NOT NULL,
  `work_order_id` VARCHAR(50) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `destination_plant_site` VARCHAR(255) NOT NULL,
  `dispatch_depot_id` VARCHAR(255) NOT NULL,
  `dispatch_depot_name` VARCHAR(255) NOT NULL,
  `mobilized_equipment_id` VARCHAR(255) NOT NULL,
  `mobilized_equipment_name` VARCHAR(255) NOT NULL,
  `transport_lowbed_plate` VARCHAR(255) NOT NULL,
  `driver_name` VARCHAR(255) NOT NULL,
  `hazmat_chemical_permit_no` VARCHAR(255) NOT NULL,
  `site_entry_security_gate_pass` VARCHAR(255) NOT NULL,
  `mobilization_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`mobilization_note_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`ecotech_lab_test_and_inspection_log_silver` (
  `test_id` VARCHAR(50) NOT NULL,
  `work_order_id` VARCHAR(50) NOT NULL,
  `circuit_loop_tag` VARCHAR(255) NOT NULL,
  `sample_point_description` VARCHAR(255) NOT NULL,
  `sample_test_date` DATE NOT NULL,
  `particle_count_4um_per_ml` INT NOT NULL,
  `particle_count_6um_per_ml` INT NOT NULL,
  `particle_count_14um_per_ml` INT NOT NULL,
  `achieved_iso4406_code` VARCHAR(50) NOT NULL,
  `achieved_nas_1638_class` VARCHAR(50) NOT NULL,
  `moisture_content_karl_fischer_ppm` DECIMAL(14,2) NOT NULL,
  `gravimetric_patch_test_result` VARCHAR(255) NOT NULL,
  `test_verdict` VARCHAR(255) NOT NULL,
  `client_qa_inspector_name` VARCHAR(255) NOT NULL,
  `inspector_badge_number` VARCHAR(255) NOT NULL,
  `standard_code` VARCHAR(255) NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`test_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`ecotech_sales_invoice_silver` (
  `invoice_id` VARCHAR(50) NOT NULL,
  `invoice_number` VARCHAR(255) NOT NULL,
  `invoice_date` DATE NOT NULL,
  `work_order_id` VARCHAR(50) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `turnaround_project_name` VARCHAR(255) NOT NULL,
  `milestone_billing_description` VARCHAR(255) NOT NULL,
  `subtotal_amount_sar` DECIMAL(18,2) NOT NULL,
  `vat_15_percent_sar` DECIMAL(18,2) NOT NULL,
  `total_invoice_amount_sar` DECIMAL(18,2) NOT NULL,
  `client_ses_or_po_reference` VARCHAR(50) NOT NULL,
  `zatca_qr_uuid` VARCHAR(100) NOT NULL,
  `payment_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`invoice_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
