-- Reorder lineage and technical metadata to the end of all Metro Silver targets.



ALTER TABLE `silver`.`client_master_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `payment_terms_days`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`project_site_master_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `project_lead_manager_clean_name`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`metro_trade_discipline_master_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `description`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`metro_boq_bill_of_quantities_master_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `base_unit_code`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`metro_construction_material_catalog_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `needs_reorder`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`metro_skilled_manpower_master_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `annual_payroll_sar`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`metro_construction_project_master_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `iso_certifications`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`metro_prime_contract_header_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `expected_performance_bond_10pct`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`metro_progress_measurement_lines_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `is_over_boq_ceiling`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`metro_material_site_delivery_note_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `is_mill_cert_verified`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`metro_site_inspection_request_qa_log_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `is_wir_approved`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;

ALTER TABLE `silver`.`metro_interim_payment_certificate_invoice_silver`
  MODIFY COLUMN `source_file_name` VARCHAR(255) NULL AFTER `is_paid`,
  MODIFY COLUMN `source_system` VARCHAR(100) NULL AFTER `source_file_name`,
  MODIFY COLUMN `division_name` VARCHAR(100) NULL AFTER `source_system`,
  MODIFY COLUMN `source_load_id` VARCHAR(64) NULL AFTER `division_name`,
  MODIFY COLUMN `source_ingested_at` DATETIME(6) NULL AFTER `source_load_id`,
  MODIFY COLUMN `ingested_at` DATETIME(6) NOT NULL AFTER `source_ingested_at`,
  MODIFY COLUMN `updated_at` DATETIME(6) NOT NULL AFTER `ingested_at`,
  MODIFY COLUMN `source_table` VARCHAR(128) NOT NULL AFTER `updated_at`,
  MODIFY COLUMN `row_hash` CHAR(64) NOT NULL AFTER `source_table`;
