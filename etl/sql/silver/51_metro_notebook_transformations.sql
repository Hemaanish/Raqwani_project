-- Metro-only lineage and conformed UOM columns from Notebook Transformations.xlsx.
-- The apply_silver_ddl.py runner skips existing ADD COLUMN operations.

ALTER TABLE `silver`.`client_master_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`client_master_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`client_master_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`client_master_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`client_master_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;

ALTER TABLE `silver`.`project_site_master_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`project_site_master_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`project_site_master_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`project_site_master_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`project_site_master_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;

ALTER TABLE `silver`.`metro_trade_discipline_master_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_trade_discipline_master_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_trade_discipline_master_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_trade_discipline_master_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`metro_trade_discipline_master_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;

ALTER TABLE `silver`.`metro_boq_bill_of_quantities_master_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_boq_bill_of_quantities_master_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_boq_bill_of_quantities_master_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_boq_bill_of_quantities_master_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`metro_boq_bill_of_quantities_master_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;
ALTER TABLE `silver`.`metro_boq_bill_of_quantities_master_silver` ADD COLUMN `uom_code` VARCHAR(20) NULL;
ALTER TABLE `silver`.`metro_boq_bill_of_quantities_master_silver` ADD COLUMN `pack_size` VARCHAR(100) NULL;

ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `uom_code` VARCHAR(20) NULL;
ALTER TABLE `silver`.`metro_construction_material_catalog_silver` ADD COLUMN `pack_size` VARCHAR(100) NULL;

ALTER TABLE `silver`.`metro_skilled_manpower_master_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_skilled_manpower_master_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_skilled_manpower_master_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_skilled_manpower_master_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`metro_skilled_manpower_master_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;

ALTER TABLE `silver`.`metro_construction_project_master_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_construction_project_master_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_construction_project_master_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_construction_project_master_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`metro_construction_project_master_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;

ALTER TABLE `silver`.`metro_prime_contract_header_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_prime_contract_header_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_prime_contract_header_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_prime_contract_header_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`metro_prime_contract_header_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;

ALTER TABLE `silver`.`metro_progress_measurement_lines_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_progress_measurement_lines_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_progress_measurement_lines_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_progress_measurement_lines_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`metro_progress_measurement_lines_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;

ALTER TABLE `silver`.`metro_material_site_delivery_note_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_material_site_delivery_note_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_material_site_delivery_note_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_material_site_delivery_note_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`metro_material_site_delivery_note_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;
ALTER TABLE `silver`.`metro_material_site_delivery_note_silver` ADD COLUMN `uom_code` VARCHAR(20) NULL;
ALTER TABLE `silver`.`metro_material_site_delivery_note_silver` ADD COLUMN `pack_size` VARCHAR(100) NULL;

ALTER TABLE `silver`.`metro_site_inspection_request_qa_log_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_site_inspection_request_qa_log_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_site_inspection_request_qa_log_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_site_inspection_request_qa_log_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`metro_site_inspection_request_qa_log_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;

ALTER TABLE `silver`.`metro_interim_payment_certificate_invoice_silver` ADD COLUMN `source_file_name` VARCHAR(255) NULL;
ALTER TABLE `silver`.`metro_interim_payment_certificate_invoice_silver` ADD COLUMN `source_system` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_interim_payment_certificate_invoice_silver` ADD COLUMN `division_name` VARCHAR(100) NULL;
ALTER TABLE `silver`.`metro_interim_payment_certificate_invoice_silver` ADD COLUMN `source_load_id` VARCHAR(64) NULL;
ALTER TABLE `silver`.`metro_interim_payment_certificate_invoice_silver` ADD COLUMN `source_ingested_at` DATETIME(6) NULL;
