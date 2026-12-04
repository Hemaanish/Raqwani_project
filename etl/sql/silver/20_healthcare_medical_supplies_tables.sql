CREATE TABLE IF NOT EXISTS `silver`.`medical_category_master_silver` (
  `category_id` VARCHAR(50) NOT NULL,
  `category_name` VARCHAR(255) NOT NULL,
  `category_description` VARCHAR(255) NOT NULL,
  `sfda_classification` VARCHAR(255) NOT NULL,
  `typical_clients` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_product_catalog_silver` (
  `product_id` VARCHAR(50) NOT NULL,
  `category_id` VARCHAR(50) NOT NULL,
  `category_name` VARCHAR(255) NOT NULL,
  `brand_name` VARCHAR(255) NOT NULL,
  `product_name` VARCHAR(255) NOT NULL,
  `model_or_sku` VARCHAR(255) NOT NULL,
  `sfda_mdma_number` VARCHAR(50) NOT NULL,
  `storage_condition` VARCHAR(255) NOT NULL,
  `unit_of_measure` VARCHAR(255) NOT NULL,
  `uom_code` VARCHAR(20) NULL,
  `pack_conversion_qty` DECIMAL(14,2) NULL,
  `base_unit_code` VARCHAR(20) NULL,
  `unit_cost_sar` DECIMAL(18,2) NOT NULL,
  `unit_price_sar` DECIMAL(18,2) NOT NULL,
  `quantity_on_hand` DECIMAL(14,2) NOT NULL,
  `quantity_allocated` DECIMAL(14,2) NOT NULL,
  `quantity_available` DECIMAL(14,2) NOT NULL,
  `quantity_sold_ytd` DECIMAL(14,2) NOT NULL,
  `reorder_level_qty` DECIMAL(14,2) NOT NULL,
  `stock_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`product_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_service_catalog_silver` (
  `service_code` VARCHAR(50) NOT NULL,
  `service_name` VARCHAR(255) NOT NULL,
  `service_category` VARCHAR(255) NOT NULL,
  `compliance_standard` VARCHAR(255) NOT NULL,
  `pricing_model` VARCHAR(255) NOT NULL,
  `standard_rate_sar` DECIMAL(18,2) NOT NULL,
  `crew_included` VARCHAR(255) NOT NULL,
  `description` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`service_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_contract_header_silver` (
  `contract_id` VARCHAR(50) NOT NULL,
  `contract_number` VARCHAR(255) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `contract_type` VARCHAR(255) NOT NULL,
  `scope_description` VARCHAR(512) NOT NULL,
  `assigned_project_site_id` VARCHAR(50) NOT NULL,
  `assigned_project_site_name` VARCHAR(255) NOT NULL,
  `start_date` DATE NOT NULL,
  `end_date` DATE NOT NULL,
  `total_contract_value_sar` DECIMAL(18,2) NOT NULL,
  `contract_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`contract_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_batch_inventory_silver` (
  `batch_id` VARCHAR(50) NOT NULL,
  `product_id` VARCHAR(50) NOT NULL,
  `product_name` VARCHAR(255) NOT NULL,
  `warehouse_id` VARCHAR(50) NOT NULL,
  `warehouse_name` VARCHAR(255) NOT NULL,
  `batch_lot_number` VARCHAR(255) NOT NULL,
  `manufacture_date` DATE NOT NULL,
  `expiry_date` DATE NOT NULL,
  `batch_quantity` DECIMAL(14,2) NOT NULL,
  `sfda_release_status` VARCHAR(50) NOT NULL,
  `storage_temp_verified_celsius` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_ambulance_clinic_fleet_silver` (
  `service_code` VARCHAR(50) NOT NULL,
  `unit_id` VARCHAR(50) NOT NULL,
  `unit_type` VARCHAR(255) NOT NULL,
  `make_model_or_size` VARCHAR(255) NOT NULL,
  `plate_or_serial_no` VARCHAR(255) NOT NULL,
  `year_commissioned` VARCHAR(255) NOT NULL,
  `compliance_rating` VARCHAR(255) NOT NULL,
  `onboard_key_equipment` VARCHAR(255) NOT NULL,
  `assigned_depot_id` VARCHAR(255) NOT NULL,
  `assigned_depot_name` VARCHAR(255) NOT NULL,
  `rental_status` VARCHAR(50) NOT NULL,
  `daily_rate_sar` DECIMAL(18,2) NOT NULL,
  `monthly_rate_sar` DECIMAL(18,2) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`unit_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_biomedical_service_log_silver` (
  `service_log_id` VARCHAR(50) NOT NULL,
  `product_id` VARCHAR(50) NOT NULL,
  `device_name` VARCHAR(255) NOT NULL,
  `serial_number` VARCHAR(255) NOT NULL,
  `installed_location` VARCHAR(255) NOT NULL,
  `calibration_date` DATE NOT NULL,
  `next_calibration_due` DATE NOT NULL,
  `test_equipment_used` VARCHAR(255) NOT NULL,
  `calibration_standard` VARCHAR(255) NOT NULL,
  `inspection_result` VARCHAR(255) NOT NULL,
  `biomedical_engineer_name` VARCHAR(255) NOT NULL,
  `biomedical_engineer_designation` VARCHAR(100) NULL,
  `sfda_cert_number` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`service_log_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_order_and_deployment_lines_silver` (
  `order_line_id` VARCHAR(50) NOT NULL,
  `contract_id` VARCHAR(50) NOT NULL,
  `line_type` VARCHAR(255) NOT NULL,
  `reference_id` VARCHAR(255) NOT NULL,
  `item_description` VARCHAR(255) NOT NULL,
  `batch_lot_number` VARCHAR(255) NOT NULL,
  `quantity_or_duration` DECIMAL(14,2) NOT NULL,
  `unit_of_measure` VARCHAR(255) NOT NULL,
  `uom_code` VARCHAR(20) NULL,
  `pack_conversion_qty` DECIMAL(14,2) NULL,
  `base_unit_code` VARCHAR(20) NULL,
  `unit_rate_sar` DECIMAL(18,2) NOT NULL,
  `line_total_sar` DECIMAL(18,2) NOT NULL,
  `deployment_location` VARCHAR(255) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`order_line_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_dispatch_delivery_note_silver` (
  `delivery_note_id` VARCHAR(50) NOT NULL,
  `delivery_note_number` VARCHAR(255) NOT NULL,
  `contract_id` VARCHAR(50) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `destination_site_name` VARCHAR(255) NOT NULL,
  `dispatch_depot_id` VARCHAR(255) NOT NULL,
  `dispatch_depot_name` VARCHAR(255) NOT NULL,
  `delivery_date` DATE NOT NULL,
  `transport_vehicle_plate` VARCHAR(255) NOT NULL,
  `driver_name` VARCHAR(255) NOT NULL,
  `temperature_datalogger_check` DECIMAL(5,2) NOT NULL,
  `temperature_datalogger_status` VARCHAR(255) NULL,
  `handover_inspection_status` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`delivery_note_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_sales_invoice_silver` (
  `invoice_id` VARCHAR(50) NOT NULL,
  `invoice_number` VARCHAR(255) NOT NULL,
  `invoice_date` DATE NOT NULL,
  `contract_id` VARCHAR(50) NOT NULL,
  `client_id` VARCHAR(50) NOT NULL,
  `client_name` VARCHAR(255) NOT NULL,
  `billing_period_description` VARCHAR(255) NOT NULL,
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

CREATE TABLE IF NOT EXISTS `silver`.`medical_category_client_type_silver` (
  `category_id` VARCHAR(50) NOT NULL,
  `client_type` VARCHAR(255) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `source_record_id` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`category_id`, `client_type`),
  KEY `ix_medical_category_client_type` (`client_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_fleet_unit_equipment_silver` (
  `unit_id` VARCHAR(50) NOT NULL,
  `equipment_name` VARCHAR(255) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `source_record_id` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`unit_id`, `equipment_name`),
  KEY `ix_medical_fleet_equipment_name` (`equipment_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver`.`medical_service_test_equipment_silver` (
  `service_log_id` VARCHAR(50) NOT NULL,
  `test_equipment_name` VARCHAR(255) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `source_record_id` VARCHAR(50) NOT NULL,
  `ingested_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `row_hash` CHAR(64) NOT NULL,
  PRIMARY KEY (`service_log_id`, `test_equipment_name`),
  KEY `ix_medical_test_equipment_name` (`test_equipment_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
