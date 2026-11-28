"""Metro Construction Bronze-to-Silver ETL.

Reads the configured Metro entity tables from MySQL ``bronze`` and writes
typed, validated rows to ``silver``. Silver operational tables are created in
``silver_stagging`` as requested for this project.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import os
import re
import traceback
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import pymysql
from dotenv import load_dotenv
from pymysql.cursors import DictCursor

from raqwani_etl.config.settings import Settings
from raqwani_etl.divisions.metro_construction.entities import (
    DIVISION_CONFIG,
    SOURCE_FILES,
)


DIVISION = "Metro Construction and Maintenance"
SOURCE_DB_DEFAULT = "bronze"
TARGET_DB_DEFAULT = "silver"
CONTROL_DB_DEFAULT = "silver_stagging"
CHUNK_SIZE_DEFAULT = 5000
TRANSFORMATION_VERSION = "metro-v3-metro-date-order"
TECHNICAL_COLUMNS = {
    "ingested_at": "DATETIME(6) NOT NULL",
    "updated_at": "DATETIME(6) NOT NULL",
    "source_table": "VARCHAR(128) NOT NULL",
    "row_hash": "CHAR(64) NOT NULL",
}

# The Metro dictionary omits keys on some entities. These candidates follow
# the domain identifiers in the dictionary and are checked for source-column
# existence and duplicate keys before the first write.
METRO_KEY_OVERRIDES = {
    "client_master.csv": ("client_id",),
    "project_site_master.csv": ("project_site_id",),
    "metro_construction_project_master.csv": ("project_id",),
    "metro_prime_contract_header.csv": ("contract_id",),
    "metro_interim_payment_certificate_invoice.csv": ("ipc_invoice_id",),
}

LOAD_ORDER = (
    "client_master.csv",
    "project_site_master.csv",
    "metro_trade_discipline_master.csv",
    "metro_boq_bill_of_quantities_master.csv",
    "metro_construction_material_catalog.csv",
    "metro_skilled_manpower_master.csv",
    "metro_construction_project_master.csv",
    "metro_prime_contract_header.csv",
    "metro_progress_measurement_lines.csv",
    "metro_material_site_delivery_note.csv",
    "metro_site_inspection_request_qa_log.csv",
    "metro_interim_payment_certificate_invoice.csv",
)

AUDIT_DDL = {
    "etl_silver_batch_log": """
      CREATE TABLE IF NOT EXISTS {db}.etl_silver_batch_log (
        batch_id CHAR(36) PRIMARY KEY,
        pipeline_name VARCHAR(128) NOT NULL,
        division_name VARCHAR(100) NOT NULL,
        load_mode VARCHAR(24) NOT NULL,
        batch_status VARCHAR(24) NOT NULL,
        start_time DATETIME(6) NOT NULL,
        end_time DATETIME(6) NULL,
        entities_total INT NOT NULL DEFAULT 0,
        entities_succeeded INT NOT NULL DEFAULT 0,
        entities_failed INT NOT NULL DEFAULT 0,
        rows_scanned BIGINT NOT NULL DEFAULT 0,
        rows_inserted BIGINT NOT NULL DEFAULT 0,
        rows_updated BIGINT NOT NULL DEFAULT 0,
        rows_unchanged BIGINT NOT NULL DEFAULT 0,
        source_duplicate_rows BIGINT NOT NULL DEFAULT 0,
        rows_rejected BIGINT NOT NULL DEFAULT 0,
        rows_warned BIGINT NOT NULL DEFAULT 0,
        error_summary TEXT NULL
      ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    "etl_silver_entity_log": """
      CREATE TABLE IF NOT EXISTS {db}.etl_silver_entity_log (
        entity_log_id BIGINT AUTO_INCREMENT PRIMARY KEY,
        batch_id CHAR(36) NOT NULL,
        source_table VARCHAR(128) NOT NULL,
        target_table VARCHAR(128) NOT NULL,
        entity_status VARCHAR(24) NOT NULL,
        rows_scanned BIGINT NOT NULL DEFAULT 0,
        rows_inserted BIGINT NOT NULL DEFAULT 0,
        rows_updated BIGINT NOT NULL DEFAULT 0,
        rows_unchanged BIGINT NOT NULL DEFAULT 0,
        source_duplicate_rows BIGINT NOT NULL DEFAULT 0,
        rows_rejected BIGINT NOT NULL DEFAULT 0,
        rows_warned BIGINT NOT NULL DEFAULT 0,
        duplicate_keys BIGINT NOT NULL DEFAULT 0,
        start_time DATETIME(6) NOT NULL,
        end_time DATETIME(6) NULL,
        error_message TEXT NULL,
        KEY ix_silver_entity_batch (batch_id),
        KEY ix_silver_entity_source (source_table)
      ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    "etl_silver_reject_log": """
      CREATE TABLE IF NOT EXISTS {db}.etl_silver_reject_log (
        reject_id BIGINT AUTO_INCREMENT PRIMARY KEY,
        batch_id CHAR(36) NOT NULL,
        source_table VARCHAR(128) NOT NULL,
        target_table VARCHAR(128) NOT NULL,
        source_load_id CHAR(36) NULL,
        source_file_name VARCHAR(255) NULL,
        source_ingested_at DATETIME(6) NULL,
        business_key_value VARCHAR(512) NULL,
        rule_id VARCHAR(64) NOT NULL,
        severity VARCHAR(16) NOT NULL,
        rejection_reason TEXT NOT NULL,
        raw_record_json JSON NOT NULL,
        rejected_at DATETIME(6) NOT NULL,
        KEY ix_silver_reject_batch (batch_id),
        KEY ix_silver_reject_source (source_table)
      ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    "etl_silver_error_log": """
      CREATE TABLE IF NOT EXISTS {db}.etl_silver_error_log (
        error_id BIGINT AUTO_INCREMENT PRIMARY KEY,
        batch_id CHAR(36) NOT NULL,
        source_table VARCHAR(128) NULL,
        chunk_offset BIGINT NULL,
        error_category VARCHAR(64) NOT NULL,
        error_message TEXT NOT NULL,
        stack_trace LONGTEXT NULL,
        occurred_at DATETIME(6) NOT NULL,
        KEY ix_silver_error_batch (batch_id)
      ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    "etl_silver_load_state": """
      CREATE TABLE IF NOT EXISTS {db}.etl_silver_load_state (
        state_id BIGINT AUTO_INCREMENT PRIMARY KEY,
        source_table VARCHAR(128) NOT NULL,
        target_table VARCHAR(128) NOT NULL,
        last_batch_id CHAR(36) NULL,
        last_committed_offset BIGINT NOT NULL DEFAULT 0,
        snapshot_row_count BIGINT NOT NULL DEFAULT 0,
        load_status VARCHAR(24) NOT NULL DEFAULT 'PENDING',
        transformation_version VARCHAR(32) NOT NULL,
        updated_at DATETIME(6) NOT NULL,
        last_error_message TEXT NULL,
        UNIQUE KEY uq_silver_state_source (source_table)
      ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
}


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def quote_identifier(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value):
        raise ValueError(f"Unsafe MySQL identifier: {value!r}")
    return f"`{value}`"


def qualified(database: str, table: str) -> str:
    return f"{quote_identifier(database)}.{quote_identifier(table)}"


def load_dictionary(path: Path) -> dict[str, list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        grouped: dict[str, list[dict[str, str]]] = {}
        for row in csv.DictReader(stream):
            grouped.setdefault(row["table_name"], []).append(row)
    return grouped


def source_and_target(filename: str) -> tuple[str, str]:
    stem = Path(filename).stem
    source = f"{stem}_bronze"
    silver_stem = stem if stem.startswith("metro_") else f"metro_{stem}"
    return source, f"{silver_stem}_silver"


def key_columns(filename: str, columns: list[dict[str, str]]) -> tuple[str, ...]:
    override = METRO_KEY_OVERRIDES.get(filename)
    if override:
        return override
    declared = tuple(
        col["column_name"]
        for col in columns
        if col.get("key_type", "").strip().upper() == "PRIMARY KEY"
    )
    if not declared:
        raise ValueError(f"No verified or configured business key for {filename}")
    return declared


def mysql_type(dictionary_type: str) -> str:
    value = dictionary_type.strip().upper()
    if re.fullmatch(r"VARCHAR\(\d+\)", value):
        return value
    if re.fullmatch(r"DECIMAL\(\d+,\d+\)", value):
        return value
    if value in {"DATE", "DATETIME", "TIMESTAMP", "INT", "BIGINT", "BOOLEAN", "TEXT"}:
        return "TINYINT(1)" if value == "BOOLEAN" else value
    raise ValueError(f"Unsupported Silver target type in data dictionary: {dictionary_type!r}")


def target_column_type(column: dict[str, str], is_key: bool = False) -> str:
    """Return a target type whose key index fits MySQL's utf8mb4 byte limit."""
    base_type = mysql_type(column["data_type"])
    if is_key:
        match = re.fullmatch(r"VARCHAR\((\d+)\)", base_type)
        if match and int(match.group(1)) > 255:
            return "VARCHAR(255)"
    return base_type


def ensure_control_schema(connection, database: str) -> None:
    db = quote_identifier(database)
    with connection.cursor() as cursor:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        for statement in AUDIT_DDL.values():
            cursor.execute(statement.format(db=db))
        for table in ("etl_silver_batch_log", "etl_silver_entity_log"):
            cursor.execute(
                "SELECT COUNT(*) AS present FROM information_schema.columns "
                "WHERE table_schema=%s AND table_name=%s AND column_name='source_duplicate_rows'",
                (database, table),
            )
            if not cursor.fetchone()["present"]:
                cursor.execute(
                    f"ALTER TABLE {qualified(database, table)} "
                    "ADD COLUMN source_duplicate_rows BIGINT NOT NULL DEFAULT 0"
                )
    connection.commit()


def ensure_silver_schema(connection, database: str) -> None:
    with connection.cursor() as cursor:
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS {quote_identifier(database)} "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
    connection.commit()


def ensure_target_table(
    connection,
    silver_db: str,
    target: str,
    columns: list[dict[str, str]],
    keys: tuple[str, ...],
) -> None:
    defs = []
    names = {col["column_name"] for col in columns}
    missing_keys = set(keys) - names
    if missing_keys:
        raise ValueError(f"Business key columns missing from dictionary for {target}: {sorted(missing_keys)}")
    for col in columns:
        nullable = (
            "NOT NULL"
            if col["column_name"] in keys or col["is_nullable"].strip().upper() != "YES"
            else "NULL"
        )
        defs.append(
            f"{quote_identifier(col['column_name'])} "
            f"{target_column_type(col, col['column_name'] in keys)} {nullable}"
        )
    defs.extend(f"{quote_identifier(name)} {definition}" for name, definition in TECHNICAL_COLUMNS.items())
    defs.append("PRIMARY KEY (" + ",".join(quote_identifier(key) for key in keys) + ")")
    sql = (
        f"CREATE TABLE IF NOT EXISTS {qualified(silver_db, target)} "
        f"({', '.join(defs)}) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
    )
    with connection.cursor() as cursor:
        cursor.execute(sql)
        for key in keys:
            cursor.execute(
                "SELECT IS_NULLABLE,CHARACTER_MAXIMUM_LENGTH FROM information_schema.columns "
                "WHERE table_schema=%s AND table_name=%s AND column_name=%s",
                (silver_db, target, key),
            )
            metadata = cursor.fetchone()
            key_column = next(col for col in columns if col["column_name"] == key)
            desired_type = target_column_type(key_column, True)
            desired_length_match = re.fullmatch(r"VARCHAR\((\d+)\)", desired_type)
            desired_length = int(desired_length_match.group(1)) if desired_length_match else None
            current_length = metadata["CHARACTER_MAXIMUM_LENGTH"] if metadata else None
            needs_modify = bool(
                metadata and (
                    metadata["IS_NULLABLE"] == "YES"
                    or (desired_length is not None and current_length is not None and current_length > desired_length)
                )
            )
            if needs_modify:
                cursor.execute(
                    f"SELECT COUNT(*) AS null_keys FROM {qualified(silver_db, target)} "
                    f"WHERE {quote_identifier(key)} IS NULL"
                )
                if cursor.fetchone()["null_keys"]:
                    raise ValueError(f"Existing Silver table {target} contains NULL business keys in {key}")
                if desired_length is not None:
                    cursor.execute(
                        f"SELECT MAX(CHAR_LENGTH({quote_identifier(key)})) AS max_key_length "
                        f"FROM {qualified(silver_db, target)}"
                    )
                    max_length = cursor.fetchone()["max_key_length"] or 0
                    if max_length > desired_length:
                        raise ValueError(
                            f"Existing Silver key {target}.{key} has length {max_length}; "
                            f"cannot safely narrow it to {desired_type}"
                        )
                cursor.execute(
                    f"ALTER TABLE {qualified(silver_db, target)} MODIFY COLUMN "
                    f"{quote_identifier(key)} {desired_type} NOT NULL"
                )
    connection.commit()


def _parse_decimal(value: str) -> Decimal:
    cleaned = value.strip().replace("SAR", "").replace("sar", "").replace(" ", "")
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        # A comma-only number is ambiguous (decimal or grouping); do not guess.
        raise ValueError("ambiguous comma-formatted decimal")
    return Decimal(cleaned)


def parse_date(value: Any) -> date:
    """Parse Metro source date formats to a canonical Python date.

    Bronze profiling established these Metro source conventions across its
    date columns: slash-separated numeric dates are day/month/year; hyphen-
    separated numeric dates are month-day-year. Silver stores both as DATE.
    """
    if isinstance(value, datetime):
        if value.time().replace(tzinfo=None).isoformat() != "00:00:00":
            raise ValueError("time component is not midnight for a DATE field")
        return value.date()
    if isinstance(value, date):
        return value

    text = str(value).strip()
    datetime_formats = (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%f",
    )
    for pattern in datetime_formats:
        try:
            parsed = datetime.strptime(text, pattern)
            if parsed.time() != datetime.min.time():
                raise ValueError("time component is not midnight for a DATE field")
            return parsed.date()
        except ValueError as exc:
            if "time component" in str(exc):
                raise

    for pattern in (
        "%Y-%m-%d", "%Y/%m/%d",
        "%d-%b-%Y", "%d-%B-%Y",
        "%b-%d-%Y", "%B-%d-%Y",
    ):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            continue

    numeric = re.fullmatch(r"(\d{1,2})([-/])(\d{1,2})\2(\d{4})", text)
    if numeric:
        first, _, second, year = numeric.groups()
        first_num, second_num, year_num = int(first), int(second), int(year)
        if numeric.group(2) == "/":
            # Observed Metro slash convention: DD/MM/YYYY.
            day_num, month_num = first_num, second_num
        elif numeric.group(2) == "-":
            # Observed Metro hyphen convention: MM-DD-YYYY.
            month_num, day_num = first_num, second_num
        else:
            raise ValueError(f"unsupported numeric date separator: {text!r}")
        try:
            return date(year_num, month_num, day_num)
        except ValueError as exc:
            raise ValueError(f"invalid date: {text!r}") from exc

    raise ValueError(f"invalid date: {text!r}")


def convert_value(value: Any, dictionary_type: str) -> Any:
    if value is None:
        return None
    if isinstance(value, str):
        value = value.strip()
        if value == "":
            return None
    kind = dictionary_type.strip().upper()
    if kind.startswith("VARCHAR") or kind == "TEXT":
        return str(value).strip() if isinstance(value, str) else str(value)
    if kind.startswith("DECIMAL"):
        return _parse_decimal(str(value))
    if kind in {"INT", "BIGINT"}:
        text = str(value).strip()
        if not re.fullmatch(r"[+-]?\d+", text):
            raise ValueError(f"invalid integer: {text!r}")
        return int(text)
    if kind == "DATE":
        return parse_date(value)
    if kind in {"BOOLEAN", "BOOL"}:
        normalized = str(value).strip().lower()
        if normalized in {"1", "true", "yes", "y", "active"}:
            return 1
        if normalized in {"0", "false", "no", "n", "inactive"}:
            return 0
        raise ValueError(f"invalid boolean: {value!r}")
    return value


def json_default(value: Any) -> Any:
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return format(value, "f")
    return str(value)


def canonical_hash(values: dict[str, Any], columns: list[dict[str, str]]) -> str:
    payload = []
    for column in columns:
        name = column["column_name"]
        value = values.get(name)
        if isinstance(value, Decimal):
            encoded = format(value.normalize(), "f")
        elif isinstance(value, (date, datetime)):
            encoded = value.isoformat()
        elif value is None:
            encoded = None
        else:
            encoded = str(value)
        payload.append([name, encoded])
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def validate_metro_row(values: dict[str, Any]) -> list[tuple[str, str, str]]:
    """Return (rule_id, severity, reason) findings for Metro data."""
    findings: list[tuple[str, str, str]] = []
    table = str(values.get("__source_table", ""))
    if table.endswith("metro_prime_contract_header_bronze"):
        start, end = values.get("start_date"), values.get("end_date")
        if start and end and start > end:
            findings.append(("METRO_CONTRACT_DATE_ORDER", "ERROR", "start_date is after end_date"))
    if table.endswith("metro_progress_measurement_lines_bronze"):
        for field in ("contract_planned_quantity", "installed_cumulative_quantity", "unit_rate_sar", "earned_value_sar"):
            value = values.get(field)
            if value is not None and value < 0:
                findings.append(("METRO_PROGRESS_NEGATIVE", "ERROR", f"{field} cannot be negative"))
        progress = values.get("progress_percentage")
        if progress is not None and not Decimal("0") <= progress <= Decimal("100"):
            findings.append(("METRO_PROGRESS_PERCENT_RANGE", "ERROR", "progress_percentage must be between 0 and 100"))
        quantity, rate, earned = (
            values.get("installed_cumulative_quantity"),
            values.get("unit_rate_sar"),
            values.get("earned_value_sar"),
        )
        if quantity is not None and rate is not None and earned is not None:
            expected = (quantity * rate).quantize(Decimal("0.01"))
            if expected != earned:
                findings.append(("METRO_EARNED_VALUE_RECON", "WARN", f"earned_value_sar={earned}; quantity*rate={expected}"))
    if table.endswith("metro_material_site_delivery_note_bronze"):
        qty = values.get("delivered_quantity")
        if qty is not None and qty < 0:
            findings.append(("METRO_DELIVERY_QTY_NEGATIVE", "ERROR", "delivered_quantity cannot be negative"))
    if table.endswith("metro_interim_payment_certificate_invoice_bronze"):
        fields = (
            values.get("gross_work_done_sar"),
            values.get("contract_retention_10_percent_sar"),
            values.get("net_subtotal_amount_sar"),
        )
        if all(value is not None for value in fields):
            gross, retention, net = fields
            if gross - retention != net:
                findings.append(("METRO_IPC_RETENTION_RECON", "WARN", "gross work less retention differs from net subtotal"))
        net, vat, total = (
            values.get("net_subtotal_amount_sar"),
            values.get("vat_15_percent_sar"),
            values.get("total_amount_payable_sar"),
        )
        if all(value is not None for value in (net, vat, total)) and net + vat != total:
            findings.append(("METRO_IPC_TOTAL_RECON", "WARN", "net subtotal plus VAT differs from payable total"))
    return findings


def normalize_and_validate(
    raw: dict[str, Any],
    filename: str,
    columns: list[dict[str, str]],
    keys: tuple[str, ...],
) -> tuple[dict[str, Any] | None, list[tuple[str, str, str]]]:
    values: dict[str, Any] = {}
    findings: list[tuple[str, str, str]] = []
    for col in columns:
        name = col["column_name"]
        original = raw.get(name)
        try:
            converted = convert_value(original, col["data_type"])
        except (ValueError, InvalidOperation, OverflowError) as exc:
            findings.append(("TYPE_CONVERSION", "ERROR", f"{name}: {exc}"))
            continue
        if converted is None and col["is_nullable"].strip().upper() != "YES":
            findings.append(("REQUIRED_VALUE", "ERROR", f"required column {name} is empty"))
        if name in keys and isinstance(converted, str):
            capacity_match = re.fullmatch(r"VARCHAR\((\d+)\)", target_column_type(col, True))
            if capacity_match and len(converted) > int(capacity_match.group(1)):
                findings.append((
                    "BUSINESS_KEY_TOO_LONG", "ERROR",
                    f"{name} length {len(converted)} exceeds Silver key capacity {capacity_match.group(1)}",
                ))
        values[name] = converted
    key_value = [values.get(key) for key in keys]
    if any(value is None or value == "" for value in key_value):
        findings.append(("BUSINESS_KEY_REQUIRED", "ERROR", f"missing business key: {', '.join(keys)}"))
    values["__source_table"] = source_and_target(filename)[0]
    findings.extend(validate_metro_row(values))
    errors = [finding for finding in findings if finding[1] == "ERROR"]
    return (None if errors else values), findings


def validate_source_table(connection, bronze_db: str, source: str, columns: list[dict[str, str]], keys: tuple[str, ...]) -> tuple[int, set[tuple[Any, ...]]]:
    expected = {col["column_name"] for col in columns} | {
        "_source_file_name", "_source_system", "_division_name", "_load_id", "_ingested_at"
    }
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COLUMN_NAME FROM information_schema.columns WHERE table_schema=%s AND table_name=%s",
            (bronze_db, source),
        )
        actual = {row["COLUMN_NAME"] for row in cursor.fetchall()}
        if not actual:
            raise ValueError(f"Bronze source table not found: {bronze_db}.{source}")
        missing = expected - actual
        if missing:
            raise ValueError(f"Bronze schema drift in {source}; missing columns: {sorted(missing)}")
        key_sql = ",".join(quote_identifier(key) for key in keys)
        cursor.execute(
            f"SELECT {key_sql},COUNT(*) AS duplicate_count FROM {qualified(bronze_db, source)} "
            f"GROUP BY {key_sql} HAVING COUNT(*) > 1"
        )
        duplicate_groups = cursor.fetchall()
        duplicate_rows = sum(int(group["duplicate_count"]) - 1 for group in duplicate_groups)
        business_names = [col["column_name"] for col in columns]
        conflicting_keys: set[tuple[Any, ...]] = set()
        for group in duplicate_groups:
            where_sql = " AND ".join(f"{quote_identifier(key)}=%s" for key in keys)
            cursor.execute(
                f"SELECT {','.join(quote_identifier(name) for name in business_names)} "
                f"FROM {qualified(bronze_db, source)} WHERE {where_sql}",
                tuple(group[key] for key in keys),
            )
            hashes = set()
            for raw in cursor.fetchall():
                values, _ = normalize_and_validate(raw, f"{source.removesuffix('_bronze')}.csv", columns, keys)
                if values is not None:
                    hashes.add(canonical_hash({name: values.get(name) for name in business_names}, columns))
            if len(hashes) > 1:
                conflicting_keys.add(tuple(group[key] for key in keys))
        return duplicate_rows, conflicting_keys


FK_PARENT_TARGETS = {
    "client_master": "metro_client_master_silver",
    "project_site_master": "metro_project_site_master_silver",
    "metro_prime_contract_header": "metro_prime_contract_header_silver",
    "contract_header": "metro_prime_contract_header_silver",
    "metro_trade_discipline_master": "metro_trade_discipline_master_silver",
    "metro_boq_bill_of_quantities_master": "metro_boq_bill_of_quantities_master_silver",
}


def foreign_key_findings(connection, silver_db: str, columns: list[dict[str, str]], values: dict[str, Any], cache: dict[tuple[str, str, Any], bool]) -> list[tuple[str, str, str]]:
    findings = []
    for column in columns:
        match = re.search(
            r"REFERENCES\s+([A-Za-z0-9_]+)\(([A-Za-z0-9_]+)\)",
            column.get("key_type", ""), re.IGNORECASE,
        )
        if not match:
            continue
        parent_name, parent_key = match.groups()
        target = FK_PARENT_TARGETS.get(parent_name, f"{parent_name.removesuffix('_bronze')}_silver")
        current_source = values.get("__source_table", "")
        current_stem = current_source.removesuffix("_bronze")
        current_target = f"{current_stem if current_stem.startswith('metro_') else 'metro_' + current_stem}_silver"
        if target == current_target:
            # Some Metro dictionary rows label the entity's own identifier as
            # a reference to a generic legacy header name.
            continue
        foreign_value = values.get(column["column_name"])
        if foreign_value is None:
            continue
        cache_key = (target, parent_key, foreign_value)
        if cache_key not in cache:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT 1 FROM {qualified(silver_db, target)} "
                    f"WHERE {quote_identifier(parent_key)}=%s LIMIT 1", (foreign_value,),
                )
                cache[cache_key] = cursor.fetchone() is not None
        if not cache[cache_key]:
            findings.append(("FOREIGN_KEY_ORPHAN", "ERROR", f"{column['column_name']}={foreign_value!r} has no {target}.{parent_key}"))
    return findings


def get_resume_state(cursor, control_db: str, source: str) -> dict[str, Any] | None:
    cursor.execute(
        f"SELECT * FROM {qualified(control_db, 'etl_silver_load_state')} WHERE source_table=%s",
        (source,),
    )
    return cursor.fetchone()


def save_state(
    cursor,
    control_db: str,
    source: str,
    target: str,
    batch_id: str,
    offset: int,
    snapshot_rows: int,
    status: str,
    error: str | None = None,
) -> None:
    cursor.execute(
        f"""INSERT INTO {qualified(control_db, 'etl_silver_load_state')}
        (source_table,target_table,last_batch_id,last_committed_offset,snapshot_row_count,
         load_status,transformation_version,updated_at,last_error_message)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE target_table=VALUES(target_table),last_batch_id=VALUES(last_batch_id),
          last_committed_offset=VALUES(last_committed_offset),snapshot_row_count=VALUES(snapshot_row_count),
          load_status=VALUES(load_status),transformation_version=VALUES(transformation_version),
          updated_at=VALUES(updated_at),last_error_message=VALUES(last_error_message)""",
        (source, target, batch_id, offset, snapshot_rows, status, TRANSFORMATION_VERSION, utcnow(), error),
    )


def write_reject(
    cursor,
    control_db: str,
    batch_id: str,
    source: str,
    target: str,
    raw: dict[str, Any],
    keys: tuple[str, ...],
    rule_id: str,
    severity: str,
    reason: str,
) -> None:
    key_value = "|".join(str(raw.get(key, "")) for key in keys)[:512] or None
    cursor.execute(
        f"""INSERT INTO {qualified(control_db, 'etl_silver_reject_log')}
        (batch_id,source_table,target_table,source_load_id,source_file_name,source_ingested_at,
         business_key_value,rule_id,severity,rejection_reason,raw_record_json,rejected_at)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (
            batch_id, source, target, raw.get("_load_id"), raw.get("_source_file_name"),
            raw.get("_ingested_at"), key_value, rule_id, severity, reason,
            json.dumps(raw, ensure_ascii=False, default=json_default), utcnow(),
        ),
    )


def load_entity(
    connection,
    batch_id: str,
    filename: str,
    columns: list[dict[str, str]],
    bronze_db: str,
    silver_db: str,
    control_db: str,
    chunk_size: int,
    resume: bool,
    dry_run: bool,
    logger: logging.Logger,
) -> dict[str, int | str]:
    source, target = source_and_target(filename)
    keys = key_columns(filename, columns)
    duplicate_rows, conflicting_keys = validate_source_table(connection, bronze_db, source, columns, keys)
    if not dry_run:
        ensure_target_table(connection, silver_db, target, columns, keys)
    with connection.cursor() as cursor:
        cursor.execute(f"SELECT COUNT(*) AS row_count FROM {qualified(bronze_db, source)}")
        snapshot_rows = int(cursor.fetchone()["row_count"])
    offset = 0
    if resume and not dry_run:
        with connection.cursor() as cursor:
            state = get_resume_state(cursor, control_db, source)
            if state and state["load_status"] in {"FAILED", "RUNNING"}:
                same_version = state["transformation_version"] == TRANSFORMATION_VERSION
                offset = int(state["last_committed_offset"]) if same_version else 0
                if int(state["snapshot_row_count"]) != snapshot_rows:
                    raise ValueError(
                        f"Cannot safely resume {source}: source row count changed from "
                        f"{state['snapshot_row_count']} to {snapshot_rows}; rerun without --resume"
                    )
    counts = {"rows_scanned": 0, "rows_inserted": 0, "rows_updated": 0,
              "rows_unchanged": 0, "source_duplicate_rows": 0,
              "rows_rejected": 0, "rows_warned": 0,
              "duplicate_keys": duplicate_rows}
    column_names = [col["column_name"] for col in columns]
    select_names = column_names + [
        "_source_file_name", "_source_system", "_division_name", "_load_id", "_ingested_at"
    ]
    # Order by lineage so the first exact duplicate is deterministic. Conflicting
    # key groups are quarantined in full during row validation below.
    order_names = ["_ingested_at", "_load_id"] + list(keys)
    order_sql = ",".join(quote_identifier(name) for name in dict.fromkeys(order_names))
    fk_cache: dict[tuple[str, str, Any], bool] = {}
    seen_source_keys: set[tuple[Any, ...]] = set()
    if offset:
        key_sql = ",".join(quote_identifier(key) for key in keys)
        with connection.cursor() as cursor:
            cursor.execute(
                f"SELECT DISTINCT {key_sql} FROM (SELECT {key_sql} "
                f"FROM {qualified(bronze_db, source)} ORDER BY {order_sql} LIMIT %s) AS prior_source_rows",
                (offset,),
            )
            seen_source_keys.update(tuple(row[key] for key in keys) for row in cursor.fetchall())
    while offset < snapshot_rows:
        source_sql = (
            f"SELECT {','.join(quote_identifier(name) for name in select_names)} "
            f"FROM {qualified(bronze_db, source)} ORDER BY {order_sql} LIMIT %s OFFSET %s"
        )
        with connection.cursor() as cursor:
            cursor.execute(source_sql, (chunk_size, offset))
            raw_rows = cursor.fetchall()
        if not raw_rows:
            break
        before_counts = counts.copy()
        accepted: list[tuple[dict[str, Any], dict[str, Any], str]] = []
        rejected: list[tuple[dict[str, Any], str, str, str]] = []
        warnings: list[tuple[dict[str, Any], str, str, str]] = []
        for raw in raw_rows:
            raw_key = tuple(raw.get(key) for key in keys)
            counts["rows_scanned"] += 1
            if raw_key in conflicting_keys:
                rejected.append((raw, "DUPLICATE_CONFLICT", "ERROR",
                                 "multiple Bronze rows share this business key but have different normalized business values"))
                counts["source_duplicate_rows"] += 1
                counts["rows_rejected"] += 1
                continue
            values, findings = normalize_and_validate(raw, filename, columns, keys)
            if values is not None and not dry_run:
                findings.extend(foreign_key_findings(connection, silver_db, columns, values, fk_cache))
                if any(severity == "ERROR" for _, severity, _ in findings):
                    values = None
            for rule_id, severity, reason in findings:
                if severity == "ERROR":
                    rejected.append((raw, rule_id, severity, reason))
                else:
                    warnings.append((raw, rule_id, severity, reason))
                    counts["rows_warned"] += 1
            if values is None:
                counts["rows_rejected"] += 1
                continue
            business_values = {name: values.get(name) for name in column_names}
            row_hash = canonical_hash(business_values, columns)
            accepted.append((raw, business_values, row_hash))

        if not dry_run:
            connection.begin()
            try:
                with connection.cursor() as cursor:
                    for raw, rule_id, severity, reason in rejected:
                        write_reject(cursor, control_db, batch_id, source, target, raw, keys,
                                     rule_id, severity, reason)
                    for raw, rule_id, severity, reason in warnings:
                        write_reject(cursor, control_db, batch_id, source, target, raw, keys,
                                     rule_id, severity, reason)
                    for raw, values, row_hash in accepted:
                        source_key = tuple(values[key] for key in keys)
                        if source_key in seen_source_keys:
                            counts["source_duplicate_rows"] += 1
                            counts["rows_rejected"] += 1
                            write_reject(
                                cursor, control_db, batch_id, source, target, raw, keys,
                                "DUPLICATE_EXACT", "ERROR",
                                "additional Bronze row repeats a business key with identical normalized business values",
                            )
                            continue
                        seen_source_keys.add(source_key)
                        key_filter = " AND ".join(f"{quote_identifier(key)}=%s" for key in keys)
                        cursor.execute(
                            f"SELECT row_hash FROM {qualified(silver_db, target)} WHERE {key_filter}",
                            tuple(values[key] for key in keys),
                        )
                        old = cursor.fetchone()
                        now = utcnow()
                        insert_cols = column_names + list(TECHNICAL_COLUMNS)
                        insert_vals = [values.get(name) for name in column_names] + [
                            now, now, source, row_hash,
                        ]
                        update_cols = [name for name in column_names if name not in keys]
                        update_sql = ",".join(
                            f"{quote_identifier(name)}=VALUES({quote_identifier(name)})" for name in update_cols
                        )
                        update_sql += ",`updated_at`=IF(`row_hash`<>VALUES(`row_hash`),VALUES(`updated_at`),`updated_at`)"
                        update_sql += ",`row_hash`=VALUES(`row_hash`),`source_table`=VALUES(`source_table`)"
                        sql = (
                            f"INSERT INTO {qualified(silver_db, target)} "
                            f"({','.join(quote_identifier(name) for name in insert_cols)}) "
                            f"VALUES ({','.join(['%s'] * len(insert_cols))}) "
                            f"ON DUPLICATE KEY UPDATE {update_sql}"
                        )
                        cursor.execute(sql, insert_vals)
                        if old is None:
                            counts["rows_inserted"] += 1
                        elif old["row_hash"] == row_hash:
                            counts["rows_unchanged"] += 1
                        else:
                            counts["rows_updated"] += 1
                    next_offset = offset + len(raw_rows)
                    save_state(cursor, control_db, source, target, batch_id, next_offset,
                               snapshot_rows, "RUNNING")
                    cursor.execute(
                        f"UPDATE {qualified(control_db, 'etl_silver_entity_log')} SET "
                        "rows_scanned=rows_scanned+%s,rows_inserted=rows_inserted+%s,"
                        "rows_updated=rows_updated+%s,rows_unchanged=rows_unchanged+%s,"
                        "source_duplicate_rows=source_duplicate_rows+%s,"
                        "rows_rejected=rows_rejected+%s,rows_warned=rows_warned+%s "
                        "WHERE batch_id=%s AND source_table=%s AND entity_status='RUNNING'",
                        (len(raw_rows), counts["rows_inserted"] - before_counts["rows_inserted"],
                         counts["rows_updated"] - before_counts["rows_updated"],
                         counts["rows_unchanged"] - before_counts["rows_unchanged"],
                         counts["source_duplicate_rows"] - before_counts["source_duplicate_rows"],
                         counts["rows_rejected"] - before_counts["rows_rejected"],
                         counts["rows_warned"] - before_counts["rows_warned"], batch_id, source),
                    )
                connection.commit()
            except Exception:
                connection.rollback()
                raise
        else:
            next_offset = offset + len(raw_rows)
        offset = next_offset
        logger.info("%s scanned through %d/%d rows", source, offset, snapshot_rows)

    if not dry_run:
        with connection.cursor() as cursor:
            save_state(cursor, control_db, source, target, batch_id, offset, snapshot_rows, "SUCCESS")
        connection.commit()
    return counts


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Load Metro Construction MySQL Bronze tables into Silver.")
    parser.add_argument("--entity", action="append", help="CSV entity name or table stem; may be repeated")
    parser.add_argument("--resume", action="store_true", help="Resume failed/in-progress entities from their committed offset")
    parser.add_argument("--dry-run", action="store_true", help="Read and validate without creating or changing Silver tables")
    parser.add_argument("--chunk-size", type=int, default=CHUNK_SIZE_DEFAULT)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    if args.chunk_size < 1:
        raise ValueError("--chunk-size must be positive")
    load_dotenv()
    settings = Settings.load(division="metro_construction")
    bronze_db = os.getenv("BRONZE_DB_NAME", settings.db_name or SOURCE_DB_DEFAULT)
    silver_db = os.getenv("SILVER_DB_NAME", TARGET_DB_DEFAULT)
    control_db = os.getenv("SILVER_STAGING_DB_NAME", CONTROL_DB_DEFAULT)
    for name in (bronze_db, silver_db, control_db):
        quote_identifier(name)
    dictionary_path = settings.source_root / DIVISION_CONFIG.dictionary_filename
    dictionary = load_dictionary(dictionary_path)
    selected = set(args.entity or [])
    filenames = [filename for filename in LOAD_ORDER if not selected or filename in selected or Path(filename).stem in selected]
    unknown = selected - set(SOURCE_FILES) - {Path(name).stem for name in SOURCE_FILES}
    if unknown:
        raise ValueError(f"Unknown Metro entities: {sorted(unknown)}")
    missing_dict = [filename for filename in filenames if filename not in dictionary and filename not in DIVISION_CONFIG.supplemental_entities]
    if missing_dict:
        raise ValueError(f"Missing Metro dictionary entities: {missing_dict}")
    for filename, entity_columns in DIVISION_CONFIG.supplemental_entities.items():
        dictionary.setdefault(filename, [dict(col) for col in entity_columns])

    logger = logging.getLogger("raqwani_etl.silver.metro")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)

    connection = pymysql.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        charset="utf8mb4",
        autocommit=False,
        cursorclass=DictCursor,
    )
    batch_id = str(uuid.uuid4())
    started = utcnow()
    outcomes = []
    try:
        if not args.dry_run:
            ensure_silver_schema(connection, silver_db)
            ensure_control_schema(connection, control_db)
            with connection.cursor() as cursor:
                cursor.execute(
                    f"INSERT INTO {qualified(control_db, 'etl_silver_batch_log')} "
                    "(batch_id,pipeline_name,division_name,load_mode,batch_status,start_time,entities_total) "
                    "VALUES (%s,%s,%s,%s,'RUNNING',%s,%s)",
                    (batch_id, "metro_bronze_to_silver", DIVISION,
                     "RESUME" if args.resume else "FULL_SCAN", started, len(filenames)),
                )
            connection.commit()

        for filename in filenames:
            source, target = source_and_target(filename)
            entity_started = utcnow()
            if not args.dry_run:
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"INSERT INTO {qualified(control_db, 'etl_silver_entity_log')} "
                        "(batch_id,source_table,target_table,entity_status,start_time) "
                        "VALUES (%s,%s,%s,'RUNNING',%s)",
                        (batch_id, source, target, entity_started),
                    )
                connection.commit()
            try:
                if filename not in dictionary:
                    raise ValueError(f"No dictionary/supplemental schema for {filename}")
                counts = load_entity(
                    connection, batch_id, filename, dictionary[filename], bronze_db, silver_db,
                    control_db, args.chunk_size, args.resume, args.dry_run, logger,
                )
                counts["status"] = "SUCCESS"
                outcomes.append((source, target, counts, None, entity_started))
            except Exception as exc:
                message = str(exc)[:60000]
                logger.exception("Metro Silver entity failed: %s", source)
                if not args.dry_run:
                    connection.rollback()
                    with connection.cursor() as cursor:
                        cursor.execute(
                            f"INSERT INTO {qualified(control_db, 'etl_silver_error_log')} "
                            "(batch_id,source_table,error_category,error_message,stack_trace,occurred_at) "
                            "VALUES (%s,%s,'ENTITY_LOAD',%s,%s,%s)",
                            (batch_id, source, message, traceback.format_exc(), utcnow()),
                        )
                        state = get_resume_state(cursor, control_db, source)
                        if state:
                            save_state(cursor, control_db, source, target, batch_id,
                                       int(state["last_committed_offset"]),
                                       int(state["snapshot_row_count"]), "FAILED", message)
                        cursor.execute(
                            f"UPDATE {qualified(control_db, 'etl_silver_entity_log')} "
                            "SET entity_status='FAILED',end_time=%s,error_message=%s "
                            "WHERE batch_id=%s AND source_table=%s",
                            (utcnow(), message, batch_id, source),
                        )
                        cursor.execute(
                            f"SELECT rows_scanned,rows_inserted,rows_updated,rows_unchanged,source_duplicate_rows,rows_rejected,rows_warned,duplicate_keys "
                            f"FROM {qualified(control_db, 'etl_silver_entity_log')} WHERE batch_id=%s AND source_table=%s",
                            (batch_id, source),
                        )
                        failed_counts = cursor.fetchone() or {}
                    connection.commit()
                    outcomes.append((source, target, failed_counts, message, entity_started))
                else:
                    outcomes.append((source, target, {}, message, entity_started))
                # Parent entities load first. Stop the batch on failure so
                # downstream foreign-key checks do not query missing targets.
                logger.error("Stopping the Metro batch after failure in %s", source)
                break

            if not args.dry_run:
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"UPDATE {qualified(control_db, 'etl_silver_entity_log')} SET entity_status='SUCCESS',"
                        "duplicate_keys=%s,end_time=%s WHERE batch_id=%s AND source_table=%s",
                        (counts["duplicate_keys"], utcnow(), batch_id, source),
                    )
                connection.commit()

        failed = [result for result in outcomes if result[3]]
        totals = {name: sum(int(result[2].get(name, 0)) for result in outcomes)
                  for name in ("rows_scanned", "rows_inserted", "rows_updated", "rows_unchanged",
                               "source_duplicate_rows", "rows_rejected", "rows_warned")}
        if not args.dry_run:
            summary = "\n".join(result[3] for result in failed)
            if failed and len(outcomes) < len(filenames):
                summary += f"\nBatch stopped early; {len(filenames) - len(outcomes)} remaining entities were not attempted."
            with connection.cursor() as cursor:
                cursor.execute(
                    f"UPDATE {qualified(control_db, 'etl_silver_batch_log')} SET end_time=%s,batch_status=%s,"
                    "entities_total=%s,entities_succeeded=%s,entities_failed=%s,rows_scanned=%s,rows_inserted=%s,rows_updated=%s,"
                    "rows_unchanged=%s,source_duplicate_rows=%s,rows_rejected=%s,rows_warned=%s,error_summary=%s WHERE batch_id=%s",
                    (utcnow(), "FAILED" if failed else "SUCCESS", len(outcomes), len(outcomes) - len(failed), len(failed),
                     totals["rows_scanned"], totals["rows_inserted"], totals["rows_updated"],
                     totals["rows_unchanged"], totals["source_duplicate_rows"],
                     totals["rows_rejected"], totals["rows_warned"],
                     summary[:60000] or None, batch_id),
                )
            connection.commit()
        logger.info("Metro Silver batch %s: %s; totals=%s", batch_id,
                    "FAILED" if failed else "SUCCESS", totals)
        return 1 if failed else 0
    finally:
        connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
