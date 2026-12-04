CREATE TABLE IF NOT EXISTS `silver`.`rental_equipment_category_master_silver` (
  `category_id` VARCHAR(50) NOT NULL,
  `category_name` VARCHAR(255) NOT NULL,
  `tagline` VARCHAR(255) NOT NULL,
  `description` VARCHAR(255) NOT NULL,
  `capacity_range` VARCHAR(255) NOT NULL,
  `supported_brands` VARCHAR(255) NOT NULL,
  `operator_certification_required` VARCHAR(255) NOT NULL,
  `has_subtypes` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`rental_equipment_type_master_silver` (
  `type_id` VARCHAR(50) NOT NULL,
  `category_id` VARCHAR(50) NOT NULL,
  `type_name` VARCHAR(255) NOT NULL,
  `type_code` VARCHAR(255) NOT NULL,
  `typical_applications` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`rental_yard_location_master_silver` (
  `yard_id` VARCHAR(50) NOT NULL,
  `yard_name` VARCHAR(255) NOT NULL,
  `city` VARCHAR(255) NOT NULL,
  `region` VARCHAR(255) NOT NULL,
  `location_address` VARCHAR(255) NOT NULL,
  `yard_type` VARCHAR(255) NOT NULL,
  `capacity_sqm` VARCHAR(255) NOT NULL,
  `manager_name` VARCHAR(255) NOT NULL,
  `contact_phone` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`yard_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`rental_equipment_operator_master_silver` (
  `operator_id` VARCHAR(50) NOT NULL,
  `full_name` VARCHAR(255) NOT NULL,
  `nationality` VARCHAR(255) NOT NULL,
  `national_iqama_id` VARCHAR(255) NOT NULL,
  `trade_role` VARCHAR(255) NOT NULL,
  `aramco_cert_badge_no` VARCHAR(100) NOT NULL,
  `aramco_cert_level` VARCHAR(100) NOT NULL,
  `cert_expiry_date` DATE NOT NULL,
  `assigned_yard_id` VARCHAR(255) NOT NULL,
  `status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`operator_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`rental_equipment_fleet_master_silver` (
  `equipment_id` VARCHAR(50) NOT NULL,
  `equipment_name` VARCHAR(255) NOT NULL,
  `category_id` VARCHAR(50) NOT NULL,
  `type_id` VARCHAR(255) NOT NULL,
  `brand_make` VARCHAR(255) NOT NULL,
  `model_number` VARCHAR(255) NOT NULL,
  `capacity_value` VARCHAR(255) NOT NULL,
  `capacity_unit` VARCHAR(255) NOT NULL,
  `year_of_manufacture` VARCHAR(255) NOT NULL,
  `ownership_status` VARCHAR(50) NOT NULL,
  `chassis_vin_number` VARCHAR(255) NOT NULL,
  `plate_asset_tag` VARCHAR(255) NOT NULL,
  `aramco_sticker_no` VARCHAR(50) NOT NULL,
  `aramco_sticker_expiry` VARCHAR(50) NOT NULL,
  `third_party_cert_expiry` VARCHAR(255) NOT NULL,
  `base_hourly_rate_sar` DECIMAL(10,2) NOT NULL,
  `base_daily_rate_sar` DECIMAL(18,2) NOT NULL,
  `base_monthly_rate_sar` DECIMAL(18,2) NOT NULL,
  `current_yard_location_id` VARCHAR(50) NOT NULL,
  `availability_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`equipment_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`rental_contract_header_silver` (
  `contract_id` VARCHAR(50) NOT NULL,
  `contract_number` VARCHAR(255) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `project_site_id` VARCHAR(50) NOT NULL,
  `contract_start_date` DATE NOT NULL,
  `contract_end_date` DATE NOT NULL,
  `billing_cycle` VARCHAR(255) NOT NULL,
  `payment_terms` VARCHAR(255) NOT NULL,
  `contract_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`contract_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`rental_contract_lines_silver` (
  `contract_line_id` VARCHAR(50) NOT NULL,
  `contract_id` VARCHAR(50) NOT NULL,
  `equipment_id` VARCHAR(50) NOT NULL,
  `assigned_operator_id` VARCHAR(50) NOT NULL,
  `rate_type` VARCHAR(255) NOT NULL,
  `agreed_rate_sar` DECIMAL(18,2) NOT NULL,
  `overtime_hourly_rate_sar` DECIMAL(10,2) NOT NULL,
  `mobilization_charge_sar` DECIMAL(18,2) NOT NULL,
  `demobilization_charge_sar` DECIMAL(18,2) NOT NULL,
  `mobilization_date` DATE NOT NULL,
  `line_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`contract_line_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`rental_equipment_maintenance_log_silver` (
  `maintenance_id` VARCHAR(50) NOT NULL,
  `equipment_id` VARCHAR(50) NOT NULL,
  `equipment_name` VARCHAR(255) NOT NULL,
  `service_date` DATE NOT NULL,
  `maintenance_type` VARCHAR(255) NOT NULL,
  `servicing_yard_id` VARCHAR(50) NOT NULL,
  `hour_meter_at_service` DECIMAL(10,2) NOT NULL,
  `work_performed_description` VARCHAR(255) NOT NULL,
  `parts_cost_sar` DECIMAL(18,2) NOT NULL,
  `labor_cost_sar` DECIMAL(18,2) NOT NULL,
  `total_cost_sar` DECIMAL(18,2) NOT NULL,
  `downtime_days` INT NOT NULL,
  `maintenance_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`maintenance_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`rental_daily_equipment_timesheet_silver` (
  `timesheet_id` VARCHAR(50) NOT NULL,
  `timesheet_date` DATE NOT NULL,
  `contract_id` VARCHAR(50) NOT NULL,
  `contract_line_id` VARCHAR(50) NOT NULL,
  `equipment_id` VARCHAR(50) NOT NULL,
  `operator_id` VARCHAR(50) NOT NULL,
  `start_hour_meter` DECIMAL(10,2) NOT NULL,
  `end_hour_meter` DECIMAL(10,2) NOT NULL,
  `regular_operating_hours` DECIMAL(10,2) NOT NULL,
  `overtime_hours` DECIMAL(10,2) NOT NULL,
  `standby_hours` DECIMAL(10,2) NOT NULL,
  `breakdown_downtime_hours` DECIMAL(10,2) NOT NULL,
  `client_work_permit_number` VARCHAR(255) NOT NULL,
  `client_supervisor_sign_off` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`timesheet_id`, `contract_line_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`rental_billing_invoice_silver` (
  `invoice_id` VARCHAR(50) NOT NULL,
  `invoice_number` VARCHAR(255) NOT NULL,
  `invoice_date` DATE NOT NULL,
  `billing_month` VARCHAR(255) NOT NULL,
  `contract_id` VARCHAR(50) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `project_site_id` VARCHAR(50) NOT NULL,
  `base_rental_amount_sar` DECIMAL(18,2) NOT NULL,
  `overtime_amount_sar` DECIMAL(18,2) NOT NULL,
  `mobilization_amount_sar` DECIMAL(18,2) NOT NULL,
  `subtotal_amount_sar` DECIMAL(18,2) NOT NULL,
  `vat_15_percent_sar` DECIMAL(18,2) NOT NULL,
  `total_invoice_amount_sar` DECIMAL(18,2) NOT NULL,
  `client_ses_or_po_number` VARCHAR(50) NOT NULL,
  `payment_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`invoice_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
