import re
from datetime import datetime, timezone

from raqwani_etl.divisions import METADATA_COLUMNS
from raqwani_etl.divisions.metro_construction.entities import (
    DIVISION_NAME as METRO_DIVISION_NAME,
    SOURCE_SYSTEM as METRO_SOURCE_SYSTEM,
)


def quote(identifier: str) -> str:
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", identifier):
        raise ValueError(f"Unsafe SQL identifier: {identifier!r}")
    return f"`{identifier}`"


def mysql_type(dictionary_type: str) -> str:
    value = dictionary_type.strip().upper()
    if not re.fullmatch(
        r"(?:VARCHAR\(\d+\)|DECIMAL\(\d+,\d+\)|DATE|INT|BIGINT|TEXT|DATETIME|TIMESTAMP|BOOLEAN)",
        value,
    ):
        raise ValueError(f"Unsupported dictionary type: {dictionary_type!r}")
    # Business values stay byte-for-byte textual (after CSV decoding); typed MySQL
    # columns would normalize dates or reject formatted amounts such as "SAR 14,500.00".
    return value if value.startswith("VARCHAR(") else "VARCHAR(1024)"


def ensure_bronze_table(connection, target: str, columns: list[dict]) -> None:
    definitions = [
        f"{quote(col['column_name'])} {mysql_type(col['data_type'])} "
        f"{'NULL' if col['is_nullable'].upper() == 'YES' else 'NOT NULL'}"
        for col in columns
    ]
    definitions.extend([
        "`_source_file_name` VARCHAR(255) NOT NULL",
        "`_source_system` VARCHAR(100) NOT NULL",
        "`_division_name` VARCHAR(100) NOT NULL",
        "`_load_id` CHAR(36) NOT NULL",
        "`_ingested_at` DATETIME(6) NOT NULL",
    ])
    # No source business key is enforced: append every source row, including duplicate keys.
    with connection.cursor() as cursor:
        cursor.execute(
            f"CREATE TABLE IF NOT EXISTS {quote(target)} ({', '.join(definitions)}) ENGINE=InnoDB"
        )
        # Migrate tables created by the earlier schema, which included this metadata field.
        cursor.execute(f"SHOW COLUMNS FROM {quote(target)} LIKE '_row_hash'")
        if cursor.fetchone():
            cursor.execute(f"ALTER TABLE {quote(target)} DROP COLUMN `_row_hash`")
        cursor.execute(f"SHOW COLUMNS FROM {quote(target)}")
        existing = cursor.fetchall()
        existing_types = {
            (row["Field"], row["Type"] if "Type" in row else row["type"])
            if isinstance(row, dict) else (row[0], row[1])
            for row in existing
        }
        for column in columns:
            field = column["column_name"]
            current = next((kind for name, kind in existing_types if name == field), "")
            desired = mysql_type(column["data_type"])
            current_match = re.fullmatch(r"VARCHAR\((\d+)\)", current, re.IGNORECASE)
            desired_match = re.fullmatch(r"VARCHAR\((\d+)\)", desired, re.IGNORECASE)
            needs_widening = bool(
                current_match and desired_match
                and int(current_match.group(1)) < int(desired_match.group(1))
            )
            if not current_match or needs_widening:
                nullable = "NULL" if column["is_nullable"].upper() == "YES" else "NOT NULL"
                cursor.execute(
                    f"ALTER TABLE {quote(target)} MODIFY COLUMN {quote(field)} {desired} {nullable}"
                )


def insert_batch(
    cursor,
    target: str,
    columns: list[dict],
    rows: list[list[str]],
    source_name: str,
    load_id: str,
    division_name: str = METRO_DIVISION_NAME,
    source_system: str = METRO_SOURCE_SYSTEM,
):
    names = [col["column_name"] for col in columns]
    if any(len(row) != len(names) for row in rows):
        raise ValueError(f"CSV row has a different number of fields than the documented schema: {source_name}")
    all_names = names + list(METADATA_COLUMNS)
    placeholders = ",".join(["%s"] * len(all_names))
    sql = f"INSERT INTO {quote(target)} ({','.join(quote(n) for n in all_names)}) VALUES ({placeholders})"
    ingested_at = datetime.now(timezone.utc).replace(tzinfo=None)
    values = [
        tuple(row) + (source_name, source_system, division_name, load_id, ingested_at)
        for row in rows
    ]
    cursor.executemany(sql, values)
