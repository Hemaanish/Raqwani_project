"""Metro Construction Bronze-to-Silver ETL.

Reads the configured Metro entity tables from MySQL ``bronze`` and writes
typed, validated rows to ``silver``. Silver operational tables are created in
``silver_stagging`` as requested for this project.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import traceback
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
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
from raqwani_etl.silver.divisions.metro_construction.entities import (
    CHUNK_SIZE_DEFAULT,
    DIVISION,
    DERIVED_COLUMNS,
    LATEST_WINS_FILES,
    LOAD_ORDER,
    METRO_LINEAGE_COLUMNS,
    SOURCE_ONLY_COLUMNS,
    SUPPLEMENTAL_COLUMNS,
    TECHNICAL_COLUMNS,
    TRANSFORMATION_VERSION,
    key_columns,
    load_entity_dictionary,
    source_and_target,
)
from raqwani_etl.silver.shared_entities import SHARED_MASTER_COLUMNS
from raqwani_etl.silver.metro_notebook_transformations import apply_notebook_transformations


SOURCE_DB_DEFAULT = "bronze"
TARGET_DB_DEFAULT = "silver"
CONTROL_DB_DEFAULT = "silver_stagging"

def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def quote_identifier(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value):
        raise ValueError(f"Unsafe MySQL identifier: {value!r}")
    return f"`{value}`"


def qualified(database: str, table: str) -> str:
    return f"{quote_identifier(database)}.{quote_identifier(table)}"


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


def verify_schema(connection, database: str, required_tables: tuple[str, ...]) -> None:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT SCHEMA_NAME AS schema_name FROM information_schema.schemata WHERE SCHEMA_NAME=%s",
            (database,),
        )
        if not cursor.fetchone():
            raise RuntimeError(f"Database {database!r} is missing; apply the Silver SQL DDL scripts first")
        cursor.execute(
            "SELECT TABLE_NAME AS table_name FROM information_schema.tables WHERE table_schema=%s",
            (database,),
        )
        existing = {row["table_name"] for row in cursor.fetchall()}
    missing = set(required_tables) - existing
    if missing:
        raise RuntimeError(f"Tables missing from {database}: {sorted(missing)}; apply the Silver SQL DDL scripts first")


def verify_incremental_state_columns(connection, control_db: str) -> None:
    required = {
        "load_mode", "last_successful_ingested_at", "last_successful_load_id",
        "active_run_ingested_at", "active_run_load_id",
    }
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COLUMN_NAME AS column_name FROM information_schema.columns "
            "WHERE table_schema=%s AND table_name='etl_silver_load_state'",
            (control_db,),
        )
        existing = {row["column_name"] for row in cursor.fetchall()}
    missing = required - existing
    if missing:
        raise RuntimeError(
            f"Incremental-load columns are missing from {control_db}.etl_silver_load_state: "
            f"{sorted(missing)}; apply the Metro Silver DDL migration first"
        )


def verify_target_table(connection, silver_db: str, target: str,
                        columns: list[dict[str, str]], keys: tuple[str, ...],
                        additional_columns: tuple[str, ...] = ()) -> None:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COLUMN_NAME AS column_name FROM information_schema.columns WHERE table_schema=%s AND table_name=%s",
            (silver_db, target),
        )
        actual = {row["column_name"] for row in cursor.fetchall()}
        if not actual:
            raise RuntimeError(f"Silver table {silver_db}.{target} is missing; apply the Silver SQL DDL scripts first")
        expected = {col["column_name"] for col in columns} | set(TECHNICAL_COLUMNS) | set(additional_columns)
        missing = expected - actual
        if missing:
            raise RuntimeError(f"Silver table {target} is missing columns: {sorted(missing)}")
        cursor.execute(
            "SELECT COLUMN_NAME AS column_name FROM information_schema.key_column_usage "
            "WHERE table_schema=%s AND table_name=%s AND constraint_name='PRIMARY' ORDER BY ordinal_position",
            (silver_db, target),
        )
        actual_keys = tuple(row["column_name"] for row in cursor.fetchall())
    if actual_keys != tuple(keys):
        raise RuntimeError(f"Silver table {target} primary key is {actual_keys}; expected {tuple(keys)}")


def _parse_decimal(value: str) -> Decimal:
    cleaned = re.sub(r"SAR", "", value.strip(), flags=re.IGNORECASE)
    cleaned = cleaned.replace(",", "").replace(" ", "")
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", cleaned):
        raise ValueError(f"invalid decimal or unsupported currency characters: {value!r}")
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
        if normalized in {"1", "true", "t", "yes", "y", "active"}:
            return 1
        if normalized in {"0", "false", "f", "no", "n", "inactive"}:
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
    if table.endswith("client_master_bronze"):
        cr_number = values.get("cr_number")
        if cr_number is not None and not re.fullmatch(r"\d{10}", str(cr_number)):
            findings.append(("RULE_INVALID_CR_NUMBER", "CRITICAL", "cr_number must contain exactly 10 digits"))
        credit = values.get("credit_limit_sar")
        if credit is not None and credit < 0:
            findings.append(("RULE_NEGATIVE_CREDIT_LIMIT", "CRITICAL", "credit_limit_sar cannot be negative"))
    if table.endswith("project_site_master_bronze"):
        latitude, longitude = values.get("latitude"), values.get("longitude")
        if latitude is not None and not Decimal("16") <= latitude <= Decimal("33"):
            findings.append(("RULE_GPS_LATITUDE_RANGE", "CRITICAL", "latitude must be between 16 and 33"))
        if longitude is not None and not Decimal("34") <= longitude <= Decimal("56"):
            findings.append(("RULE_GPS_LONGITUDE_RANGE", "CRITICAL", "longitude must be between 34 and 56"))
    if table.endswith("metro_trade_discipline_master_bronze"):
        if not values.get("trade_name"):
            findings.append(("RULE_TRADE_NAME_REQUIRED", "CRITICAL", "trade_name is required"))
    if table.endswith("metro_boq_bill_of_quantities_master_bronze"):
        rate = values.get("standard_unit_rate_sar")
        if rate is not None and rate <= 0:
            findings.append(("RULE_BOQ_RATE_NON_POSITIVE", "CRITICAL", "standard_unit_rate_sar must be greater than zero"))
    if table.endswith("metro_construction_material_catalog_bronze"):
        cost, price = values.get("unit_cost_sar"), values.get("unit_price_sar")
        if cost is not None and price is not None and price < cost:
            findings.append(("RULE_MATERIAL_PRICE_BELOW_COST", "CRITICAL", "unit_price_sar must be greater than or equal to unit_cost_sar"))
        for field in ("quantity_on_hand", "quantity_allocated", "quantity_available", "quantity_consumed_ytd", "reorder_level_qty"):
            if values.get(field) is not None and values[field] < 0:
                findings.append(("RULE_NEGATIVE_STOCK", "CRITICAL", f"{field} cannot be negative"))
        if values.get("quantity_on_hand") is not None and values.get("quantity_allocated") is not None and values["quantity_on_hand"] < values["quantity_allocated"]:
            findings.append(("RULE_ALLOCATED_EXCEEDS_ON_HAND", "CRITICAL", "quantity_on_hand must be at least quantity_allocated"))
    if table.endswith("metro_skilled_manpower_master_bronze"):
        payroll = values.get("monthly_payroll_sar")
        if payroll is not None and payroll <= 0:
            findings.append(("RULE_PAYROLL_NON_POSITIVE", "CRITICAL", "monthly_payroll_sar must be greater than zero"))
        if not values.get("aramco_or_sce_badge_number"):
            findings.append(("RULE_BADGE_REQUIRED", "CRITICAL", "aramco_or_sce_badge_number is required"))
    if table.endswith("metro_construction_project_master_bronze"):
        for field in ("project_name", "iso_certifications"):
            if not values.get(field):
                findings.append(("RULE_PROJECT_REQUIRED", "CRITICAL", f"{field} is required"))
    if table.endswith("metro_prime_contract_header_bronze"):
        start, end = values.get("start_date"), values.get("end_date")
        if start and end and start > end:
            findings.append(("RULE_CONTRACT_DATE_ORDER", "CRITICAL", "start_date is after end_date"))
        amount = values.get("total_contract_value_sar")
        if amount is not None and amount <= 0:
            findings.append(("RULE_CONTRACT_VALUE_NON_POSITIVE", "CRITICAL", "total_contract_value_sar must be greater than zero"))
        if not values.get("performance_bond_bank"):
            findings.append(("RULE_PERFORMANCE_BOND_BANK_REQUIRED", "CRITICAL", "performance_bond_bank is required"))
    if table.endswith("metro_progress_measurement_lines_bronze"):
        planned = values.get("contract_planned_quantity")
        installed = values.get("installed_cumulative_quantity")
        rate = values.get("unit_rate_sar")
        earned = values.get("earned_value_sar")
        if planned is not None and planned <= 0:
            findings.append(("RULE_PROGRESS_PLANNED_NON_POSITIVE", "CRITICAL", "contract_planned_quantity must be greater than zero"))
        if installed is not None and installed < 0:
            findings.append(("RULE_PROGRESS_INSTALLED_NEGATIVE", "CRITICAL", "installed_cumulative_quantity cannot be negative"))
        if rate is not None and rate <= 0:
            findings.append(("RULE_PROGRESS_RATE_NON_POSITIVE", "CRITICAL", "unit_rate_sar must be greater than zero"))
        if earned is not None and earned < 0:
            findings.append(("RULE_PROGRESS_EARNED_NEGATIVE", "CRITICAL", "earned_value_sar cannot be negative"))
        progress = values.get("progress_percentage")
        if progress is not None and progress < 0:
            findings.append(("RULE_PROGRESS_PERCENT_RANGE", "CRITICAL", "progress_percentage cannot be negative"))
        if progress is not None and progress > 100:
            findings.append(("RULE_BOQ_SCOPE_OVERRUN", "WARN", "progress exceeds 100%; verify an approved variation order"))
        if installed is not None and rate is not None and earned is not None:
            expected = (installed * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if abs(expected - earned) > Decimal("0.05"):
                findings.append(("RULE_EARNED_VALUE_RECON", "CRITICAL", f"earned_value_sar={earned}; expected={expected}; tolerance=0.05"))
    if table.endswith("metro_material_site_delivery_note_bronze"):
        qty = values.get("delivered_quantity")
        if qty is not None and qty <= 0:
            findings.append(("RULE_DELIVERY_QTY_NON_POSITIVE", "CRITICAL", "delivered_quantity must be greater than zero"))
        if not values.get("mill_test_certificate_ref"):
            findings.append(("RULE_MILL_CERT_REQUIRED", "CRITICAL", "mill_test_certificate_ref is required"))
    if table.endswith("metro_site_inspection_request_qa_log_bronze"):
        if not values.get("inspector_badge_id"):
            findings.append(("RULE_INSPECTOR_BADGE_REQUIRED", "CRITICAL", "inspector_badge_id is required"))
        if values.get("inspection_result") not in {"Approved & Accepted", "Rejected", "Conditional"}:
            findings.append(("RULE_INSPECTION_RESULT_INVALID", "CRITICAL", "inspection_result must be Approved & Accepted, Rejected, or Conditional"))
    if table.endswith("metro_interim_payment_certificate_invoice_bronze"):
        if values.get("payment_status") not in {"Paid", "Pending", "Overdue"}:
            findings.append(("RULE_PAYMENT_STATUS_INVALID", "CRITICAL", "payment_status must be Paid, Pending, or Overdue"))
    if table.endswith("metro_interim_payment_certificate_invoice_bronze"):
        gross, retention, net = values.get("gross_work_done_sar"), values.get("contract_retention_10_percent_sar"), values.get("net_subtotal_amount_sar")
        vat, total = values.get("vat_15_percent_sar"), values.get("total_amount_payable_sar")
        if gross is not None and gross < 0:
            findings.append(("RULE_IPC_GROSS_NEGATIVE", "CRITICAL", "gross_work_done_sar cannot be negative"))
        expected_retention = values.get("expected_retention_sar")
        if retention is not None and expected_retention is not None and abs(retention - expected_retention) > Decimal("0.05"):
            findings.append(("RULE_IPC_RETENTION_RECON", "CRITICAL", f"retention={retention}; expected={expected_retention}; tolerance=0.05"))
        if all(value is not None for value in (gross, retention, net)) and abs(net - (gross - retention)) > Decimal("0.02"):
            findings.append(("RULE_IPC_NET_RECON", "CRITICAL", "net subtotal differs from gross less retention by more than 0.02"))
        expected_vat = values.get("expected_vat_15_sar")
        if vat is not None and expected_vat is not None and abs(vat - expected_vat) > Decimal("0.02"):
            findings.append(("RULE_IPC_VAT_RECON", "CRITICAL", f"VAT={vat}; expected on net={expected_vat}; tolerance=0.02"))
        if all(value is not None for value in (net, vat, total)) and abs(total - (net + vat)) > Decimal("0.02"):
            findings.append(("RULE_IPC_TOTAL_RECON", "CRITICAL", "total payable differs from net subtotal plus VAT by more than 0.02"))
        qr_uuid = values.get("zatca_qr_uuid")
        if qr_uuid is not None and not re.fullmatch(r"ZATCA-METRO-\d{8}-\d{4}", str(qr_uuid)):
            findings.append(("RULE_ZATCA_UUID_FORMAT", "CRITICAL", "zatca_qr_uuid does not match ZATCA-METRO-YYYYMMDD-NNNN"))
    if table.endswith("metro_construction_material_catalog_bronze"):
        on_hand = values.get("quantity_on_hand")
        allocated = values.get("quantity_allocated")
        available = values.get("quantity_available")
        if None not in (on_hand, allocated, available) and on_hand - allocated != available:
            findings.append((
                "RULE_INVENTORY_BALANCE", "CRITICAL",
                "quantity_available must equal quantity_on_hand minus quantity_allocated",
            ))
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
        if name in DERIVED_COLUMNS:
            continue
        original = raw.get(name)
        if name in keys and isinstance(original, str) and original.strip().casefold() == "null":
            findings.append(("RULE_PK_NULL", "CRITICAL", f"primary key {name} contains the literal NULL token"))
            values[name] = None
            continue
        try:
            converted = convert_value(original, col["data_type"])
        except (ValueError, InvalidOperation, OverflowError) as exc:
            findings.append(("TYPE_CONVERSION", "CRITICAL", f"{name}: {exc}"))
            continue
        if converted is None and col["is_nullable"].strip().upper() != "YES":
            findings.append(("REQUIRED_VALUE", "CRITICAL", f"required column {name} is empty"))
        if name in keys and isinstance(converted, str):
            capacity_match = re.fullmatch(r"VARCHAR\((\d+)\)", target_column_type(col, True))
            if capacity_match and len(converted) > int(capacity_match.group(1)):
                findings.append((
                    "BUSINESS_KEY_TOO_LONG", "CRITICAL",
                    f"{name} length {len(converted)} exceeds Silver key capacity {capacity_match.group(1)}",
                ))
        values[name] = converted
    key_value = [values.get(key) for key in keys]
    if any(value is None or value == "" or (isinstance(value, str) and not value.strip()) for value in key_value):
        findings.append(("RULE_PK_NULL", "CRITICAL", f"primary key is NULL, blank, or whitespace: {', '.join(keys)}"))
    values["__source_table"] = source_and_target(filename)[0]
    for source_name in SOURCE_ONLY_COLUMNS.get(filename, ()):
        values[source_name] = raw.get(source_name)
    findings.extend(apply_notebook_transformations(values, filename))
    findings.extend(validate_metro_row(values))
    errors = [finding for finding in findings if finding[1] in {"ERROR", "CRITICAL"}]
    return (None if errors else values), findings


def validate_source_table(
    connection, bronze_db: str, source: str, columns: list[dict[str, str]],
    keys: tuple[str, ...], where_sql: str = "", where_params: tuple[Any, ...] = (),
) -> tuple[int, set[tuple[Any, ...]]]:
    expected = {col["column_name"] for col in columns if col["column_name"] not in DERIVED_COLUMNS} | {
        "_source_file_name", "_source_system", "_division_name", "_load_id", "_ingested_at"
    } | set(SOURCE_ONLY_COLUMNS.get(filename, ()))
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
        predicate = f" WHERE {where_sql}" if where_sql else ""
        cursor.execute(
            f"SELECT {key_sql},COUNT(*) AS duplicate_count FROM {qualified(bronze_db, source)} "
            f"{predicate} GROUP BY {key_sql} HAVING COUNT(*) > 1",
            where_params,
        )
        duplicate_groups = cursor.fetchall()
        duplicate_rows = sum(int(group["duplicate_count"]) - 1 for group in duplicate_groups)
        business_names = [col["column_name"] for col in columns
                          if col["column_name"] not in DERIVED_COLUMNS]
        source_only = list(SOURCE_ONLY_COLUMNS.get(source.removesuffix("_bronze") + ".csv", ()))
        selected_business_names = list(dict.fromkeys(business_names + source_only))
        conflicting_keys: set[tuple[Any, ...]] = set()
        for group in duplicate_groups:
            key_filter = " AND ".join(f"{quote_identifier(key)}=%s" for key in keys)
            group_filter = f"({key_filter})" + (f" AND ({where_sql})" if where_sql else "")
            cursor.execute(
                f"SELECT {','.join(quote_identifier(name) for name in selected_business_names)} "
                f"FROM {qualified(bronze_db, source)} WHERE {group_filter}",
                tuple(group[key] for key in keys) + where_params,
            )
            hashes = set()
            for raw in cursor.fetchall():
                values, _ = normalize_and_validate(raw, f"{source.removesuffix('_bronze')}.csv", columns, keys)
                if values is not None:
                    hashes.add(canonical_hash({name: values.get(name) for name in business_names}, columns))
            if len(hashes) > 1:
                conflicting_keys.add(tuple(group[key] for key in keys))
        return duplicate_rows, conflicting_keys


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
    load_mode: str = "FULL_SCAN",
    last_successful: tuple[datetime, str] | None = None,
    active_highwater: tuple[datetime, str] | None = None,
) -> None:
    cursor.execute(
        f"""INSERT INTO {qualified(control_db, 'etl_silver_load_state')}
        (source_table,target_table,last_batch_id,last_committed_offset,snapshot_row_count,
         load_status,transformation_version,updated_at,last_error_message,load_mode,
         last_successful_ingested_at,last_successful_load_id,active_run_ingested_at,active_run_load_id)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE target_table=VALUES(target_table),last_batch_id=VALUES(last_batch_id),
          last_committed_offset=VALUES(last_committed_offset),snapshot_row_count=VALUES(snapshot_row_count),
          load_status=VALUES(load_status),transformation_version=VALUES(transformation_version),
          updated_at=VALUES(updated_at),last_error_message=VALUES(last_error_message),
          load_mode=VALUES(load_mode),
          last_successful_ingested_at=IF(VALUES(load_status)='SUCCESS' AND VALUES(last_successful_ingested_at) IS NOT NULL,VALUES(last_successful_ingested_at),last_successful_ingested_at),
          last_successful_load_id=IF(VALUES(load_status)='SUCCESS' AND VALUES(last_successful_load_id) IS NOT NULL,VALUES(last_successful_load_id),last_successful_load_id),
          active_run_ingested_at=IF(VALUES(load_status)='SUCCESS',NULL,COALESCE(VALUES(active_run_ingested_at),active_run_ingested_at)),
          active_run_load_id=IF(VALUES(load_status)='SUCCESS',NULL,COALESCE(VALUES(active_run_load_id),active_run_load_id))""",
        (source, target, batch_id, offset, snapshot_rows, status, TRANSFORMATION_VERSION,
         utcnow(), error, load_mode,
         last_successful[0] if status == "SUCCESS" and last_successful else None,
         last_successful[1] if status == "SUCCESS" and last_successful else None,
         active_highwater[0] if active_highwater else None,
         active_highwater[1] if active_highwater else None),
    )


def bronze_highwater(connection, bronze_db: str, source: str) -> tuple[datetime, str] | None:
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT `_ingested_at`,`_load_id` FROM {qualified(bronze_db, source)} "
            "WHERE `_ingested_at` IS NOT NULL AND `_load_id` IS NOT NULL "
            "ORDER BY `_ingested_at` DESC,`_load_id` DESC LIMIT 1"
        )
        row = cursor.fetchone()
    return (row["_ingested_at"], str(row["_load_id"])) if row else None


def verify_bronze_watermark_values(connection, bronze_db: str, source: str) -> None:
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT COUNT(*) AS invalid_count FROM {qualified(bronze_db, source)} "
            "WHERE `_ingested_at` IS NULL OR `_load_id` IS NULL"
        )
        invalid_count = int(cursor.fetchone()["invalid_count"])
    if invalid_count:
        raise ValueError(
            f"Cannot run incremental load for {source}: {invalid_count} Bronze rows have NULL "
            "_ingested_at or _load_id; repair/standardize source lineage first"
        )


def watermark_predicate(
    lower: tuple[datetime, str] | None, upper: tuple[datetime, str] | None,
) -> tuple[str, tuple[Any, ...]]:
    clauses: list[str] = []
    params: list[Any] = []
    if lower:
        clauses.append("(`_ingested_at`>%s OR (`_ingested_at`=%s AND `_load_id`>%s))")
        params.extend((lower[0], lower[0], lower[1]))
    if upper:
        clauses.append("(`_ingested_at`<%s OR (`_ingested_at`=%s AND `_load_id`<=%s))")
        params.extend((upper[0], upper[0], upper[1]))
    return " AND ".join(clauses), tuple(params)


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
    incremental: bool,
    dry_run: bool,
    logger: logging.Logger,
) -> dict[str, int | str]:
    source, target = source_and_target(filename)
    keys = key_columns(filename, columns)
    with connection.cursor() as cursor:
        state = get_resume_state(cursor, control_db, source) if not dry_run else None
    resumed = bool(resume and state and state["load_status"] in {"FAILED", "RUNNING"})
    if resumed:
        mode = state.get("load_mode", "FULL_SCAN")
        incremental = mode == "INCREMENTAL"
        lower = None
        if incremental and state.get("last_successful_ingested_at") is not None:
            lower = (state["last_successful_ingested_at"], str(state["last_successful_load_id"]))
        upper = None
        if incremental and state.get("active_run_ingested_at") is not None:
            upper = (state["active_run_ingested_at"], str(state["active_run_load_id"]))
    else:
        mode = "INCREMENTAL" if incremental else "FULL_SCAN"
        lower = None
        if incremental and state and state.get("last_successful_ingested_at") is not None:
            lower = (state["last_successful_ingested_at"], str(state["last_successful_load_id"]))
        upper = bronze_highwater(connection, bronze_db, source) if incremental else bronze_highwater(
            connection, bronze_db, source
        )
    if incremental:
        verify_bronze_watermark_values(connection, bronze_db, source)
    if incremental and not upper:
        # No Bronze lineage watermark is available yet (empty source or old rows).
        # The first incremental execution establishes a baseline full snapshot.
        mode, lower, upper = "FULL_SCAN", None, bronze_highwater(connection, bronze_db, source)
    if lower and upper and upper < lower:
        raise ValueError(f"Bronze watermark moved backwards for {source}; verify source lineage before loading")
    where_sql, where_params = watermark_predicate(lower if mode == "INCREMENTAL" else None,
                                                  upper if mode == "INCREMENTAL" else None)
    duplicate_rows, conflicting_keys = validate_source_table(
        connection, bronze_db, source, columns, keys, where_sql, where_params
    )
    if filename in LATEST_WINS_FILES:
        conflicting_keys = set()
    if not dry_run:
        verify_target_table(
            connection, silver_db, target, columns, keys,
            tuple(METRO_LINEAGE_COLUMNS),
        )
    with connection.cursor() as cursor:
        cursor.execute(f"SELECT COUNT(*) AS row_count FROM {qualified(bronze_db, source)}"
                       + (f" WHERE {where_sql}" if where_sql else ""), where_params)
        snapshot_rows = int(cursor.fetchone()["row_count"])
    offset = 0
    if resumed:
        same_version = state["transformation_version"] == TRANSFORMATION_VERSION
        offset = int(state["last_committed_offset"]) if same_version else 0
        if int(state["snapshot_row_count"]) != snapshot_rows:
            raise ValueError(
                f"Cannot safely resume {source}: run-window row count changed from "
                f"{state['snapshot_row_count']} to {snapshot_rows}; rerun without --resume"
            )
    counts = {"rows_scanned": 0, "rows_inserted": 0, "rows_updated": 0,
              "rows_unchanged": 0, "source_duplicate_rows": 0,
              "rows_rejected": 0, "rows_warned": 0,
              "duplicate_keys": duplicate_rows}
    if not dry_run and not resumed:
        with connection.cursor() as cursor:
            save_state(cursor, control_db, source, target, batch_id, 0, snapshot_rows,
                       "RUNNING", load_mode=mode, active_highwater=upper)
        connection.commit()
    column_names = [col["column_name"] for col in columns]
    source_column_names = [name for name in column_names if name not in DERIVED_COLUMNS]
    source_column_names.extend(name for name in SOURCE_ONLY_COLUMNS.get(filename, ())
                               if name not in source_column_names)
    select_names = source_column_names + [
        "_source_file_name", "_source_system", "_division_name", "_load_id", "_ingested_at"
    ]
    # Order by lineage so the first exact duplicate is deterministic. Conflicting
    # key groups are quarantined in full during row validation below.
    order_names = ["_ingested_at", "_load_id"] + list(keys)
    direction = " DESC" if filename in LATEST_WINS_FILES else " ASC"
    order_sql = ",".join(quote_identifier(name) + direction for name in dict.fromkeys(order_names))
    seen_source_keys: set[tuple[Any, ...]] = set()
    if offset:
        key_sql = ",".join(quote_identifier(key) for key in keys)
        with connection.cursor() as cursor:
            cursor.execute(
                f"SELECT DISTINCT {key_sql} FROM (SELECT {key_sql} "
                f"FROM {qualified(bronze_db, source)} "
                + (f"WHERE {where_sql} " if where_sql else "")
                + f"ORDER BY {order_sql} LIMIT %s) AS prior_source_rows",
                where_params + (offset,),
            )
            seen_source_keys.update(tuple(row[key] for key in keys) for row in cursor.fetchall())
    while offset < snapshot_rows:
        source_sql = (
            f"SELECT {','.join(quote_identifier(name) for name in select_names)} "
            f"FROM {qualified(bronze_db, source)} "
            + (f"WHERE {where_sql} " if where_sql else "")
            + f"ORDER BY {order_sql} LIMIT %s OFFSET %s"
        )
        with connection.cursor() as cursor:
            cursor.execute(source_sql, where_params + (chunk_size, offset))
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
            if any(value is None or not str(value).strip() or str(value).strip().casefold() == "null"
                   for value in raw_key):
                rejected.append((raw, "RULE_PK_NULL", "CRITICAL",
                                 f"primary key is NULL, blank, whitespace, or literal NULL: {', '.join(keys)}"))
                counts["rows_rejected"] += 1
                continue
            if filename in LATEST_WINS_FILES and not any(value is None for value in raw_key):
                if raw_key in seen_source_keys:
                    rejected.append((raw, "DUPLICATE_SUPERSEDED", "CRITICAL",
                                     "a newer Bronze row with the same business key was selected"))
                    counts["source_duplicate_rows"] += 1
                    counts["rows_rejected"] += 1
                    continue
                seen_source_keys.add(raw_key)
            if raw_key in conflicting_keys:
                rejected.append((raw, "DUPLICATE_CONFLICT", "ERROR",
                                 "multiple Bronze rows share this business key but have different normalized business values"))
                counts["source_duplicate_rows"] += 1
                counts["rows_rejected"] += 1
                continue
            values, findings = normalize_and_validate(raw, filename, columns, keys)
            for rule_id, severity, reason in findings:
                if severity in {"ERROR", "CRITICAL"}:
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
                        if filename not in LATEST_WINS_FILES and source_key in seen_source_keys:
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
                        lineage_columns = list(METRO_LINEAGE_COLUMNS)
                        insert_cols = column_names + lineage_columns + list(TECHNICAL_COLUMNS)
                        insert_vals = [values.get(name) for name in column_names] + [
                            raw.get("_source_file_name"), raw.get("_source_system"),
                            raw.get("_division_name"), raw.get("_load_id"), raw.get("_ingested_at"),
                        ][:len(lineage_columns)] + [now, now, source, row_hash]
                        changed = "`row_hash`<>VALUES(`row_hash`)"
                        update_cols = [name for name in column_names if name not in keys] + lineage_columns
                        update_sql = ",".join(
                            f"{quote_identifier(name)}=IF({changed},VALUES({quote_identifier(name)}),{quote_identifier(name)})"
                            for name in update_cols
                        )
                        update_sql += f",`updated_at`=IF({changed},VALUES(`updated_at`),`updated_at`)"
                        update_sql += f",`row_hash`=IF({changed},VALUES(`row_hash`),`row_hash`)"
                        update_sql += ",`source_table`=VALUES(`source_table`)"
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
                               snapshot_rows, "RUNNING", load_mode=mode,
                               active_highwater=upper)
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
            successful_highwater = upper or bronze_highwater(connection, bronze_db, source)
            save_state(cursor, control_db, source, target, batch_id, offset, snapshot_rows,
                       "SUCCESS", load_mode=mode, last_successful=successful_highwater)
        connection.commit()
    return counts


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Load Metro Construction MySQL Bronze tables into Silver.")
    parser.add_argument("--entity", action="append", help="CSV entity name or table stem; may be repeated")
    parser.add_argument("--resume", action="store_true", help="Resume failed/in-progress entities from their committed offset")
    parser.add_argument("--incremental", action="store_true", help="Load Bronze rows newer than the last successful _ingested_at/_load_id watermark")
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
    dictionary = load_entity_dictionary(dictionary_path)
    for filename, columns in SHARED_MASTER_COLUMNS.items():
        dictionary[filename] = [dict(column) for column in columns] + [
            dict(column) for column in SUPPLEMENTAL_COLUMNS.get(filename, ())
        ]
    selected = set(args.entity or [])
    filenames = [filename for filename in LOAD_ORDER if not selected or filename in selected or Path(filename).stem in selected]
    unknown = selected - set(SOURCE_FILES) - {Path(name).stem for name in SOURCE_FILES}
    if unknown:
        raise ValueError(f"Unknown Metro entities: {sorted(unknown)}")
    missing_dict = [filename for filename in filenames if filename not in dictionary and filename not in DIVISION_CONFIG.supplemental_entities]
    if missing_dict:
        raise ValueError(f"Missing Metro dictionary entities: {missing_dict}")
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
            verify_schema(connection, control_db, (
                "etl_silver_batch_log", "etl_silver_entity_log", "etl_silver_reject_log",
                "etl_silver_error_log", "etl_silver_load_state",
            ))
            verify_incremental_state_columns(connection, control_db)
            verify_schema(connection, silver_db, ())
            with connection.cursor() as cursor:
                cursor.execute(
                    f"INSERT INTO {qualified(control_db, 'etl_silver_batch_log')} "
                    "(batch_id,pipeline_name,division_name,load_mode,batch_status,start_time,entities_total) "
                    "VALUES (%s,%s,%s,%s,'RUNNING',%s,%s)",
                    (batch_id, "metro_bronze_to_silver", DIVISION,
                     "INCREMENTAL" if args.incremental else ("RESUME" if args.resume else "FULL_SCAN"), started, len(filenames)),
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
                    control_db, args.chunk_size, args.resume, args.incremental,
                    args.dry_run, logger,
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
                            active_highwater = None
                            if state.get("active_run_ingested_at") is not None:
                                active_highwater = (
                                    state["active_run_ingested_at"],
                                    str(state["active_run_load_id"]),
                                )
                            save_state(cursor, control_db, source, target, batch_id,
                                       int(state["last_committed_offset"]),
                                       int(state["snapshot_row_count"]), "FAILED", message,
                                       load_mode=state.get("load_mode", "FULL_SCAN"),
                                       active_highwater=active_highwater)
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
                # Stop this batch on an entity failure; later entities remain unattempted.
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
