"""Audit and checkpoint schemas for the Metro Bronze loader."""

BATCH_DDL = """
CREATE TABLE IF NOT EXISTS etl_batch_logs (
  batch_id CHAR(36) PRIMARY KEY, pipeline_name VARCHAR(255) NOT NULL,
  division_name VARCHAR(100) NOT NULL, source_system VARCHAR(100) NOT NULL,
  start_time DATETIME(6) NOT NULL, end_time DATETIME(6) NULL,
  batch_status VARCHAR(32) NOT NULL, files_total INT NOT NULL DEFAULT 0,
  files_succeeded INT NOT NULL DEFAULT 0, files_failed INT NOT NULL DEFAULT 0,
  error_message TEXT NULL, created_at DATETIME(6) NOT NULL
) ENGINE=InnoDB
"""

CONTROL_DDL = """
CREATE TABLE IF NOT EXISTS etl_control_log (
  control_id BIGINT AUTO_INCREMENT PRIMARY KEY, batch_id CHAR(36) NOT NULL,
  load_id BIGINT NULL, control_name VARCHAR(128) NOT NULL, control_status VARCHAR(32) NOT NULL,
  expected_value TEXT NULL, actual_value TEXT NULL, message TEXT NULL,
  checked_at DATETIME(6) NOT NULL,
  KEY ix_control_batch (batch_id), KEY ix_control_load (load_id)
) ENGINE=InnoDB
"""

DETAIL_DDL = """
CREATE TABLE IF NOT EXISTS etl_load_detail (
  load_id BIGINT AUTO_INCREMENT PRIMARY KEY, batch_id CHAR(36) NOT NULL,
  source_file_name VARCHAR(255) NOT NULL, target_table_name VARCHAR(128) NOT NULL,
  source_row_count BIGINT NOT NULL DEFAULT 0, inserted_row_count BIGINT NOT NULL DEFAULT 0,
  last_successful_batch_number INT NOT NULL DEFAULT 0, failed_batch_number INT NULL,
  load_status VARCHAR(32) NOT NULL, start_time DATETIME(6) NOT NULL,
  end_time DATETIME(6) NULL, error_message TEXT NULL,
  KEY ix_detail_batch (batch_id), KEY ix_detail_file (source_file_name,target_table_name)
) ENGINE=InnoDB
"""

STATE_DDL = """
CREATE TABLE IF NOT EXISTS etl_load_state (
  state_id BIGINT AUTO_INCREMENT PRIMARY KEY, source_file_name VARCHAR(255) NOT NULL,
  source_system VARCHAR(100) NOT NULL, target_table_name VARCHAR(128) NOT NULL,
  last_batch_id CHAR(36) NULL, last_successful_batch_number INT NOT NULL DEFAULT 0,
  last_successful_row BIGINT NOT NULL DEFAULT 0,
  load_status VARCHAR(32) NOT NULL, updated_at DATETIME(6) NOT NULL,
  last_error_message TEXT NULL,
  UNIQUE KEY uq_load_state_file (source_system,source_file_name,target_table_name)
) ENGINE=InnoDB
"""


def audit_table(name: str, database: str) -> str:
    import re

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", database):
        raise ValueError(f"Unsafe database name: {database!r}")
    return f"`{database}`.`{name}`"


def ensure_audit_tables(connection, database: str) -> None:
    with connection.cursor() as cursor:
        for name, definition in (
            ("etl_batch_logs", BATCH_DDL),
            ("etl_control_log", CONTROL_DDL),
            ("etl_load_detail", DETAIL_DDL),
            ("etl_load_state", STATE_DDL),
        ):
            cursor.execute(definition.replace(
                f"CREATE TABLE IF NOT EXISTS {name}",
                f"CREATE TABLE IF NOT EXISTS {audit_table(name, database)}",
            ))
        # Upgrade the previous audit schema in place so existing logs/checkpoints survive.
        cursor.execute(
            "SELECT TABLE_NAME AS table_name, COLUMN_NAME AS column_name "
            "FROM information_schema.columns WHERE table_schema=%s",
            (database,),
        )
        columns = {}
        for row in cursor.fetchall():
            table, column = _metadata_pair(row, "table_name", "column_name")
            columns.setdefault(table, set()).add(column)
        cursor.execute(
            "SELECT TABLE_NAME AS table_name, INDEX_NAME AS index_name "
            "FROM information_schema.statistics WHERE table_schema=%s",
            (database,),
        )
        indexes = {}
        for row in cursor.fetchall():
            table, index = _metadata_pair(row, "table_name", "index_name")
            indexes.setdefault(table, set()).add(index)

        def rename(table, old, new, definition):
            if old in columns.get(table, set()) and new not in columns.get(table, set()):
                cursor.execute(f"ALTER TABLE {audit_table(table, database)} CHANGE COLUMN `{old}` `{new}` {definition}")
                columns[table].remove(old)
                columns[table].add(new)

        def drop(table, column):
            if column in columns.get(table, set()):
                cursor.execute(f"ALTER TABLE {audit_table(table, database)} DROP COLUMN `{column}`")
                columns[table].remove(column)

        def drop_index(table, name):
            if name in indexes.get(table, set()):
                cursor.execute(f"ALTER TABLE {audit_table(table, database)} DROP INDEX `{name}`")
                indexes[table].remove(name)

        rename("etl_batch_logs", "batch_name", "pipeline_name", "VARCHAR(255) NOT NULL")
        rename("etl_batch_logs", "total_entities", "files_total", "INT NOT NULL DEFAULT 0")
        rename("etl_batch_logs", "successful_entities", "files_succeeded", "INT NOT NULL DEFAULT 0")
        rename("etl_batch_logs", "failed_entities", "files_failed", "INT NOT NULL DEFAULT 0")

        rename("etl_control_log", "control_log_id", "control_id", "BIGINT AUTO_INCREMENT")
        rename("etl_control_log", "executed_at", "checked_at", "DATETIME(6) NOT NULL")
        if "etl_control_log" in columns and "load_id" not in columns["etl_control_log"]:
            cursor.execute(f"ALTER TABLE {audit_table('etl_control_log', database)} ADD COLUMN load_id BIGINT NULL AFTER batch_id")
            columns["etl_control_log"].add("load_id")
        drop_index("etl_control_log", "ix_control_entity")
        drop("etl_control_log", "entity_name")
        drop("etl_control_log", "control_type")
        if "etl_control_log" in columns and "ix_control_load" not in indexes.get("etl_control_log", set()):
            cursor.execute(f"ALTER TABLE {audit_table('etl_control_log', database)} ADD KEY ix_control_load (load_id)")

        rename("etl_load_detail", "load_detail_id", "load_id", "BIGINT AUTO_INCREMENT")
        rename("etl_load_detail", "source_record_count", "source_row_count", "BIGINT NOT NULL DEFAULT 0")
        rename("etl_load_detail", "inserted_count", "inserted_row_count", "BIGINT NOT NULL DEFAULT 0")
        drop_index("etl_load_detail", "ix_detail_entity")
        for column in ("entity_name", "load_type", "updated_count", "rejected_count", "skipped_count", "row_count"):
            drop("etl_load_detail", column)
        if "last_successful_batch_number" not in columns.get("etl_load_detail", set()):
            cursor.execute(f"ALTER TABLE {audit_table('etl_load_detail', database)} ADD COLUMN last_successful_batch_number INT NOT NULL DEFAULT 0")
            columns["etl_load_detail"].add("last_successful_batch_number")
        if "failed_batch_number" not in columns.get("etl_load_detail", set()):
            cursor.execute(f"ALTER TABLE {audit_table('etl_load_detail', database)} ADD COLUMN failed_batch_number INT NULL")
            columns["etl_load_detail"].add("failed_batch_number")
        if "etl_load_detail" in columns and "ix_detail_file" not in indexes.get("etl_load_detail", set()):
            cursor.execute(f"ALTER TABLE {audit_table('etl_load_detail', database)} ADD KEY ix_detail_file (source_file_name,target_table_name)")

        if "entity_name" in columns.get("etl_load_state", set()):
            # Change the unique key before renaming its indexed column.
            drop_index("etl_load_state", "uq_load_state_entity")
        rename("etl_load_state", "entity_name", "source_file_name", "VARCHAR(255) NOT NULL")
        rename("etl_load_state", "last_successful_batch_id", "last_batch_id", "CHAR(36) NULL")
        rename("etl_load_state", "last_load_status", "load_status", "VARCHAR(32) NOT NULL")
        for column in ("last_load_timestamp", "watermark_column", "last_watermark_value", "total_expected_batches", "last_failed_batch_number"):
            drop("etl_load_state", column)
        if "last_successful_batch_number" not in columns.get("etl_load_state", set()):
            cursor.execute(f"ALTER TABLE {audit_table('etl_load_state', database)} ADD COLUMN last_successful_batch_number INT NOT NULL DEFAULT 0 AFTER last_batch_id")
            columns["etl_load_state"].add("last_successful_batch_number")
        if "etl_load_state" in columns and "uq_load_state_file" not in indexes.get("etl_load_state", set()):
            cursor.execute(
                f"ALTER TABLE {audit_table('etl_load_state', database)} "
                "ADD UNIQUE KEY uq_load_state_file (source_system,source_file_name,target_table_name)"
            )
        if "load_status" in columns.get("etl_load_state", set()):
            cursor.execute(
                f"UPDATE {audit_table('etl_load_state', database)} "
                "SET load_status='success' WHERE load_status='complete'"
            )


def _metadata_pair(row, first_name: str, second_name: str):
    """Read an information_schema row from either tuple or dict cursors."""
    if isinstance(row, dict):
        normalized = {str(key).lower(): value for key, value in row.items()}
        return normalized[first_name.lower()], normalized[second_name.lower()]
    return row[0], row[1]


def move_existing_audit_tables(connection, source_database: str, target_database: str) -> list[str]:
    """Move matching audit tables to the configured audit database when absent there."""
    names = ("etl_batch_logs", "etl_control_log", "etl_load_detail", "etl_load_state")
    moved = []
    with connection.cursor() as cursor:
        for name in names:
            cursor.execute(
                "SELECT table_schema FROM information_schema.tables "
                "WHERE table_schema IN (%s,%s) AND table_name=%s",
                (source_database, target_database, name),
            )
            schemas = {row["table_schema"] if isinstance(row, dict) else row[0] for row in cursor.fetchall()}
            if source_database in schemas and target_database not in schemas:
                cursor.execute(
                    f"RENAME TABLE {audit_table(name, source_database)} TO {audit_table(name, target_database)}"
                )
                moved.append(name)
    return moved


def get_state(cursor, source_file_name: str, source_system: str, target: str, database: str):
    cursor.execute(
        f"SELECT * FROM {audit_table('etl_load_state', database)} "
        "WHERE source_file_name=%s AND source_system=%s AND target_table_name=%s",
        (source_file_name, source_system, target),
    )
    return cursor.fetchone()
