CREATE TABLE IF NOT EXISTS `silver`.`metro_trade_discipline_master_silver` (
  `trade_code` VARCHAR(50) NOT NULL,
  `trade_name` VARCHAR(255) NOT NULL,
  `division_sector` VARCHAR(255) NOT NULL,
  `governing_standard` VARCHAR(255) NOT NULL,
  `description` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`trade_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`metro_boq_bill_of_quantities_master_silver` (
  `boq_code` VARCHAR(50) NOT NULL,
  `trade_code` VARCHAR(255) NOT NULL,
  `item_description` VARCHAR(255) NOT NULL,
  `unit_of_measure` VARCHAR(255) NOT NULL,
  `standard_unit_rate_sar` DECIMAL(18,2) NOT NULL,
  `engineering_spec_reference` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`boq_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`metro_construction_material_catalog_silver` (
  `material_id` VARCHAR(50) NOT NULL,
  `trade_code` VARCHAR(255) NOT NULL,
  `material_name` VARCHAR(255) NOT NULL,
  `spec_standard` VARCHAR(255) NOT NULL,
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
  PRIMARY KEY (`material_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`metro_skilled_manpower_master_silver` (
  `manpower_id` VARCHAR(50) NOT NULL,
  `full_name` VARCHAR(255) NOT NULL,
  `designation` VARCHAR(100) NULL,
  `job_title` VARCHAR(255) NOT NULL,
  `trade_discipline_code` VARCHAR(255) NOT NULL,
  `professional_credentials` VARCHAR(255) NOT NULL,
  `aramco_or_sce_badge_number` VARCHAR(100) NOT NULL,
  `current_assigned_project_id` VARCHAR(255) NOT NULL,
  `assigned_project_name` VARCHAR(255) NOT NULL,
  `employment_status` VARCHAR(50) NOT NULL,
  `monthly_payroll_sar` DECIMAL(18,2) NOT NULL,
  `annual_payroll_sar` DECIMAL(18,2) NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`manpower_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`metro_construction_project_master_silver` (
  `project_id` VARCHAR(255) NOT NULL,
  `project_name` VARCHAR(255) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `project_location` VARCHAR(255) NOT NULL,
  `primary_sector` VARCHAR(255) NOT NULL,
  `contract_scope_summary` VARCHAR(255) NOT NULL,
  `governing_contractor` VARCHAR(255) NOT NULL,
  `iso_certifications` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`metro_prime_contract_header_silver` (
  `contract_id` VARCHAR(50) NOT NULL,
  `contract_number` VARCHAR(255) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `project_id` VARCHAR(255) NOT NULL,
  `project_name` VARCHAR(255) NOT NULL,
  `contract_type` VARCHAR(255) NOT NULL,
  `assigned_project_site_id` VARCHAR(50) NOT NULL,
  `assigned_project_site_name` VARCHAR(255) NOT NULL,
  `start_date` DATE NOT NULL,
  `end_date` DATE NOT NULL,
  `total_contract_value_sar` DECIMAL(18,2) NOT NULL,
  `performance_bond_bank` VARCHAR(255) NOT NULL,
  `contract_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`contract_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`metro_progress_measurement_lines_silver` (
  `progress_line_id` VARCHAR(50) NOT NULL,
  `contract_id` VARCHAR(50) NOT NULL,
  `boq_code` VARCHAR(255) NOT NULL,
  `item_description` VARCHAR(255) NOT NULL,
  `unit_of_measure` VARCHAR(255) NOT NULL,
  `contract_planned_quantity` DECIMAL(14,2) NOT NULL,
  `installed_cumulative_quantity` DECIMAL(14,2) NOT NULL,
  `unit_rate_sar` DECIMAL(18,2) NOT NULL,
  `earned_value_sar` DECIMAL(18,2) NOT NULL,
  `progress_percentage` DECIMAL(5,2) NOT NULL,
  `measurement_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`progress_line_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`metro_material_site_delivery_note_silver` (
  `delivery_note_id` VARCHAR(50) NOT NULL,
  `delivery_note_number` VARCHAR(255) NOT NULL,
  `contract_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `destination_project_site` VARCHAR(255) NOT NULL,
  `material_id` VARCHAR(255) NOT NULL,
  `material_name` VARCHAR(255) NOT NULL,
  `delivered_quantity` DECIMAL(14,2) NOT NULL,
  `unit_of_measure` VARCHAR(255) NOT NULL,
  `delivery_date` DATE NOT NULL,
  `carrier_truck_plate` VARCHAR(255) NOT NULL,
  `driver_name` VARCHAR(255) NOT NULL,
  `mill_test_certificate_ref` VARCHAR(255) NOT NULL,
  `site_receiving_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`delivery_note_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`metro_site_inspection_request_qa_log_silver` (
  `inspection_request_id` VARCHAR(50) NOT NULL,
  `contract_id` VARCHAR(50) NOT NULL,
  `project_name` VARCHAR(255) NOT NULL,
  `inspection_type` VARCHAR(255) NOT NULL,
  `inspection_date` DATE NOT NULL,
  `inspection_location` VARCHAR(255) NOT NULL,
  `inspection_result` VARCHAR(255) NOT NULL,
  `consultant_remarks` VARCHAR(255) NOT NULL,
  `lead_consultant_inspector` VARCHAR(255) NOT NULL,
  `inspector_badge_id` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`inspection_request_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`metro_interim_payment_certificate_invoice_silver` (
  `ipc_invoice_id` VARCHAR(255) NOT NULL,
  `invoice_number` VARCHAR(255) NOT NULL,
  `invoice_date` DATE NOT NULL,
  `contract_id` VARCHAR(50) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `project_name` VARCHAR(255) NOT NULL,
  `gross_work_done_sar` DECIMAL(18,2) NOT NULL,
  `contract_retention_10_percent_sar` DECIMAL(18,2) NOT NULL,
  `net_subtotal_amount_sar` DECIMAL(18,2) NOT NULL,
  `vat_15_percent_sar` DECIMAL(18,2) NOT NULL,
  `total_amount_payable_sar` DECIMAL(18,2) NOT NULL,
  `client_ses_or_po_reference` VARCHAR(50) NOT NULL,
  `zatca_qr_uuid` VARCHAR(100) NOT NULL,
  `payment_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`ipc_invoice_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
