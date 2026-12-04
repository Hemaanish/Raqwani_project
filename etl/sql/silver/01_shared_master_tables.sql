CREATE TABLE IF NOT EXISTS `silver`.`client_master_silver` (
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `arabic_name` VARCHAR(255) NOT NULL,
  `client_category` VARCHAR(255) NOT NULL,
  `cr_number` VARCHAR(20) NOT NULL,
  `vat_registration_number` VARCHAR(15) NOT NULL,
  `aramco_vendor_id` VARCHAR(20) NOT NULL,
  `headquarters_city` VARCHAR(255) NOT NULL,
  `country` VARCHAR(255) NOT NULL,
  `payment_terms` VARCHAR(255) NOT NULL,
  `credit_limit_sar` DECIMAL(18,2) NOT NULL,
  `is_active` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`client_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`project_site_master_silver` (
  `project_site_id` VARCHAR(50) NOT NULL,
  `project_name` VARCHAR(255) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `epc_contractor_id` VARCHAR(255) NOT NULL,
  `site_type` VARCHAR(255) NOT NULL,
  `region` VARCHAR(255) NOT NULL,
  `nearest_city` VARCHAR(255) NOT NULL,
  `gps_coordinates` VARCHAR(255) NOT NULL,
  `operating_yard_id` VARCHAR(50) NOT NULL,
  `project_lead_manager` VARCHAR(255) NOT NULL,
  `status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`project_site_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
