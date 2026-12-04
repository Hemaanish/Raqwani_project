"""Shared Silver utilities used by the Piping and Fabrication pipeline."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any


TECHNICAL_COLUMNS = {
    "ingested_at": "DATETIME(6) NOT NULL",
    "updated_at": "DATETIME(6) NOT NULL",
    "source_table": "VARCHAR(128) NOT NULL",
    "row_hash": "CHAR(64) NOT NULL",
}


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


def verify_target_table(connection, silver_db: str, target: str,
                        columns: list[dict[str, str]], keys: tuple[str, ...]) -> None:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COLUMN_NAME AS column_name FROM information_schema.columns WHERE table_schema=%s AND table_name=%s",
            (silver_db, target),
        )
        actual = {row["column_name"] for row in cursor.fetchall()}
        if not actual:
            raise RuntimeError(f"Silver table {silver_db}.{target} is missing; apply the Silver SQL DDL scripts first")
        expected = {col["column_name"] for col in columns} | set(TECHNICAL_COLUMNS)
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
    cleaned = value.strip().replace("SAR", "").replace("sar", "").replace(" ", "")
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        raise ValueError("ambiguous comma-formatted decimal")
    return Decimal(cleaned)


def parse_date(value: Any) -> date:
    if isinstance(value, datetime):
        if value.time().replace(tzinfo=None).isoformat() != "00:00:00":
            raise ValueError("time component is not midnight for a DATE field")
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    for pattern in (
        "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f",
    ):
        try:
            parsed = datetime.strptime(text, pattern)
            if parsed.time() != datetime.min.time():
                raise ValueError("time component is not midnight for a DATE field")
            return parsed.date()
        except ValueError as exc:
            if "time component" in str(exc):
                raise
    for pattern in ("%Y-%m-%d", "%Y/%m/%d", "%d-%b-%Y", "%d-%B-%Y", "%b-%d-%Y", "%B-%d-%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            continue
    numeric = re.fullmatch(r"(\d{1,2})([-/])(\d{1,2})\2(\d{4})", text)
    if numeric:
        first, separator, second, year = numeric.groups()
        if separator == "/":
            day_num, month_num = int(first), int(second)
        else:
            month_num, day_num = int(first), int(second)
        try:
            return date(int(year), month_num, day_num)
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
