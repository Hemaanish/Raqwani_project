CREATE TABLE IF NOT EXISTS `silver_stagging`.`etl_silver_batch_log` (
  `batch_id` CHAR(36) NOT NULL,
  `pipeline_name` VARCHAR(128) NOT NULL,
  `division_name` VARCHAR(100) NOT NULL,
  `load_mode` VARCHAR(24) NOT NULL,
  `batch_status` VARCHAR(24) NOT NULL,
  `start_time` DATETIME(6) NOT NULL,
  `end_time` DATETIME(6) NULL,
  `entities_total` INT NOT NULL DEFAULT 0,
  `entities_succeeded` INT NOT NULL DEFAULT 0,
  `entities_failed` INT NOT NULL DEFAULT 0,
  `rows_scanned` BIGINT NOT NULL DEFAULT 0,
  `rows_inserted` BIGINT NOT NULL DEFAULT 0,
  `rows_updated` BIGINT NOT NULL DEFAULT 0,
  `rows_unchanged` BIGINT NOT NULL DEFAULT 0,
  `source_duplicate_rows` BIGINT NOT NULL DEFAULT 0,
  `rows_rejected` BIGINT NOT NULL DEFAULT 0,
  `rows_warned` BIGINT NOT NULL DEFAULT 0,
  `error_summary` TEXT NULL,
  PRIMARY KEY (`batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver_stagging`.`etl_silver_entity_log` (
  `entity_log_id` BIGINT NOT NULL AUTO_INCREMENT,
  `batch_id` CHAR(36) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `target_table` VARCHAR(128) NOT NULL,
  `entity_status` VARCHAR(24) NOT NULL,
  `rows_scanned` BIGINT NOT NULL DEFAULT 0,
  `rows_inserted` BIGINT NOT NULL DEFAULT 0,
  `rows_updated` BIGINT NOT NULL DEFAULT 0,
  `rows_unchanged` BIGINT NOT NULL DEFAULT 0,
  `source_duplicate_rows` BIGINT NOT NULL DEFAULT 0,
  `rows_rejected` BIGINT NOT NULL DEFAULT 0,
  `rows_warned` BIGINT NOT NULL DEFAULT 0,
  `duplicate_keys` BIGINT NOT NULL DEFAULT 0,
  `start_time` DATETIME(6) NOT NULL,
  `end_time` DATETIME(6) NULL,
  `error_message` TEXT NULL,
  PRIMARY KEY (`entity_log_id`),
  KEY `ix_silver_entity_batch` (`batch_id`),
  KEY `ix_silver_entity_source` (`source_table`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver_stagging`.`etl_silver_reject_log` (
  `reject_id` BIGINT NOT NULL AUTO_INCREMENT,
  `batch_id` CHAR(36) NOT NULL,
  `source_table` VARCHAR(128) NOT NULL,
  `target_table` VARCHAR(128) NOT NULL,
  `source_load_id` CHAR(36) NULL,
  `source_file_name` VARCHAR(255) NULL,
  `source_ingested_at` DATETIME(6) NULL,
  `business_key_value` VARCHAR(512) NULL,
  `rule_id` VARCHAR(64) NOT NULL,
  `severity` VARCHAR(16) NOT NULL,
  `rejection_reason` TEXT NOT NULL,
  `raw_record_json` JSON NOT NULL,
  `rejected_at` DATETIME(6) NOT NULL,
  PRIMARY KEY (`reject_id`),
  KEY `ix_silver_reject_batch` (`batch_id`),
  KEY `ix_silver_reject_source` (`source_table`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver_stagging`.`etl_silver_error_log` (
  `error_id` BIGINT NOT NULL AUTO_INCREMENT,
  `batch_id` CHAR(36) NOT NULL,
  `source_table` VARCHAR(128) NULL,
  `chunk_offset` BIGINT NULL,
  `error_category` VARCHAR(64) NOT NULL,
  `error_message` TEXT NOT NULL,
  `stack_trace` LONGTEXT NULL,
  `occurred_at` DATETIME(6) NOT NULL,
  PRIMARY KEY (`error_id`),
  KEY `ix_silver_error_batch` (`batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `silver_stagging`.`etl_silver_load_state` (
  `state_id` BIGINT NOT NULL AUTO_INCREMENT,
  `source_table` VARCHAR(128) NOT NULL,
  `target_table` VARCHAR(128) NOT NULL,
  `last_batch_id` CHAR(36) NULL,
  `last_committed_offset` BIGINT NOT NULL DEFAULT 0,
  `snapshot_row_count` BIGINT NOT NULL DEFAULT 0,
  `load_status` VARCHAR(24) NOT NULL DEFAULT 'PENDING',
  `transformation_version` VARCHAR(64) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  `last_error_message` TEXT NULL,
  PRIMARY KEY (`state_id`),
  UNIQUE KEY `uq_silver_state_source` (`source_table`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
