"""Shared execution mechanics for the separately configured division pipelines."""

from __future__ import annotations

import argparse
import csv
import inspect
import logging
import os
import re
import traceback
import uuid
from pathlib import Path
from typing import Any

import pymysql
from dotenv import load_dotenv
from pymysql.cursors import DictCursor

from raqwani_etl.config.settings import Settings
from raqwani_etl.divisions import DivisionConfig, get_division
from raqwani_etl.silver import common as shared
from raqwani_etl.silver.shared_entities import SHARED_MASTER_COLUMNS


def _dictionary(division: DivisionConfig, path: Path, transform) -> dict[str, list[dict[str, str]]]:
    grouped: dict[str, list[dict[str, str]]] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            grouped.setdefault(row["table_name"], []).append(row)
    extras_by_file = dict(division.supplemental_columns)
    for filename, extras in getattr(transform, "SUPPLEMENTAL_COLUMNS", {}).items():
        extras_by_file[filename] = tuple(extras_by_file.get(filename, ())) + tuple(extras)
    for filename, extras in extras_by_file.items():
        items = grouped.setdefault(filename, [])
        known = {item["column_name"] for item in items}
        for extra in extras:
            if extra["column_name"] not in known:
                position = int(extra.get("position", len(items) + 1)) - 1
                items.insert(max(0, min(position, len(items))), dict(extra))
                known.add(extra["column_name"])
    for filename, columns in division.supplemental_entities.items():
        grouped.setdefault(filename, [dict(column) for column in columns])
    for filename, columns in SHARED_MASTER_COLUMNS.items():
        merged = [dict(column) for column in columns]
        known = {column["column_name"] for column in merged}
        for extra in extras_by_file.get(filename, ()):
            if extra["column_name"] not in known:
                position = int(extra.get("position", len(merged) + 1)) - 1
                merged.insert(max(0, min(position, len(merged))), dict(extra))
                known.add(extra["column_name"])
        source_only = getattr(transform, "SOURCE_ONLY_COLUMNS", {}).get(filename, set())
        grouped[filename] = [column for column in merged if column["column_name"] not in source_only]
    for filename, source_only in getattr(transform, "SOURCE_ONLY_COLUMNS", {}).items():
        if filename in grouped and filename not in SHARED_MASTER_COLUMNS:
            grouped[filename] = [column for column in grouped[filename]
                                 if column["column_name"] not in source_only]
    for filename, overrides in getattr(transform, "COLUMN_TYPE_OVERRIDES", {}).items():
        by_name = {column["column_name"]: column for column in grouped.get(filename, [])}
        for column_name, data_type in overrides.items():
            if column_name not in by_name:
                raise ValueError(f"Silver type override references unknown column {filename}.{column_name}")
            by_name[column_name]["data_type"] = data_type
    return grouped


def _key(filename: str, columns: list[dict[str, str]], transform) -> tuple[str, ...]:
    override = transform.KEY_OVERRIDES.get(filename)
    if override:
        return tuple(override)
    keys = tuple(col["column_name"] for col in columns
                 if col.get("key_type", "").strip().upper() == "PRIMARY KEY")
    if not keys:
        raise ValueError(f"No business key configured for {filename}")
    return keys


def _target(transform, filename: str) -> tuple[str, str]:
    stem = Path(filename).stem
    source = f"{stem}_bronze"
    if stem in {"client_master", "project_site_master"}:
        return source, f"{stem}_silver"
    target_stem = stem if stem.startswith(transform.TARGET_PREFIX + "_") else f"{transform.TARGET_PREFIX}_{stem}"
    return source, f"{target_stem}_silver"


def _normalize(raw: dict[str, Any], filename: str, columns: list[dict[str, str]], keys: tuple[str, ...], transform,
               references=None):
    values: dict[str, Any] = {}
    findings: list[tuple[str, str, str]] = []
    derived = set(getattr(transform, "DERIVED_COLUMNS", {}).get(filename, ()))
    boolean_fields = getattr(transform, "BOOL_FIELDS", set())
    for column in columns:
        name = column["column_name"]
        is_boolean = (Path(filename).stem, name) in boolean_fields
        try:
            value = transform.transform_value(raw.get(name), column["data_type"], name)
        except (ValueError, ArithmeticError, OverflowError) as exc:
            rule_id = "RULE_INVALID_BOOLEAN" if is_boolean else "TYPE_CONVERSION"
            findings.append((rule_id, "ERROR", f"{name}: {exc}"))
            continue
        if value is None and name not in derived and column["is_nullable"].strip().upper() != "YES":
            rule_id = "RULE_INVALID_BOOLEAN" if is_boolean else "REQUIRED_VALUE"
            findings.append((rule_id, "ERROR", f"required column {name} is empty or invalid"))
        if name in keys and isinstance(value, str):
            match = re.fullmatch(r"VARCHAR\((\d+)\)", shared.target_column_type(column, True))
            if match and len(value) > int(match.group(1)):
                findings.append(("BUSINESS_KEY_TOO_LONG", "ERROR",
                                 f"{name} length {len(value)} exceeds Silver key capacity {match.group(1)}"))
        values[name] = value
    if any(values.get(name) is None or (isinstance(values.get(name), str) and values[name].strip().casefold() in {"", "null"}) for name in keys):
        findings.append(("RULE_PK_NULL", "CRITICAL", f"missing or blank primary key: {', '.join(keys)}"))
    values["__source_table"] = f"{Path(filename).stem}_bronze"
    transform_row = getattr(transform, "transform_row", None)
    if transform_row:
        findings.extend(transform_row(values, raw, filename))
    validator = transform.validate_row
    parameters = inspect.signature(validator).parameters.values()
    accepts_references = any(parameter.name == "references" or
                             parameter.kind == inspect.Parameter.VAR_KEYWORD
                             for parameter in parameters)
    if accepts_references:
        findings.extend(validator(values, filename, references=references))
    else:
        findings.extend(validator(values, filename))
    if any(severity in {"ERROR", "CRITICAL"} for _, severity, _ in findings):
        return None, findings
    return values, findings


def _sync_configured_target_types(connection, silver_db: str, target: str, columns, keys) -> None:
    """Align business columns to the transformation manifest; preserve all metadata."""
    technical = {"ingested_at", "updated_at", "source_table", "row_hash",
                 "_source_file_name", "_source_system", "_division_name", "_load_id", "_ingested_at"}
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COLUMN_NAME AS column_name, DATA_TYPE AS data_type, COLUMN_TYPE AS column_type "
            "FROM information_schema.columns WHERE table_schema=%s AND table_name=%s", (silver_db, target))
        existing = {row["column_name"]: row for row in cursor.fetchall()}
        if not existing:
            return
        for column in columns:
            name = column["column_name"]
            if name in technical:
                continue
            desired = shared.target_column_type(column, is_key=name in keys)
            nullable = name not in keys and column.get("is_nullable", "").strip().upper() == "YES"
            if name not in existing:
                cursor.execute(
                    f"ALTER TABLE {shared.qualified(silver_db, target)} ADD COLUMN "
                    f"{shared.quote_identifier(name)} {desired} {'NULL' if nullable else 'NOT NULL DEFAULT 0'}")
                continue
            actual = existing[name]["column_type"].upper()
            if actual != desired.upper():
                if desired.upper() == "TINYINT(1)" and actual.startswith("VARCHAR"):
                    column_sql = shared.quote_identifier(name)
                    cursor.execute(
                        f"UPDATE {shared.qualified(silver_db, target)} SET {column_sql}=CASE "
                        f"WHEN LOWER(TRIM({column_sql})) IN ('true','t','yes','y','1','active') THEN 1 "
                        f"WHEN LOWER(TRIM({column_sql})) IN ('false','f','no','n','0','inactive') THEN 0 "
                        "ELSE 0 END")
                cursor.execute(
                    f"ALTER TABLE {shared.qualified(silver_db, target)} MODIFY COLUMN "
                    f"{shared.quote_identifier(name)} {desired} "
                    f"{'NULL' if nullable else 'NOT NULL'}")


def _load_references(connection, filename, transform, bronze_db: str, silver_db: str) -> dict[str, Any]:
    references: dict[str, Any] = {}
    specs = getattr(transform, "REFERENCE_SPECS", {}).get(filename, {})
    with connection.cursor() as cursor:
        for ref_name, spec in specs.items():
            table, key, *attributes = spec
            fields = (key, *attributes)
            cursor.execute(f"SELECT {','.join(shared.quote_identifier(field) for field in fields)} "
                           f"FROM {shared.qualified(silver_db, table)}")
            rows = cursor.fetchall()
            references[ref_name] = ({row[key]: row for row in rows} if attributes
                                    else {row[key] for row in rows})

        if filename == "pipe_spool_tracking_lines.csv":
            cursor.execute(f"SELECT spool_id,test_result,client_tpi_signoff FROM "
                           f"{shared.qualified(bronze_db, 'spool_qa_inspection_log_bronze')}")
            passing = set()
            for row in cursor.fetchall():
                try:
                    signed = transform.transform_value(row["client_tpi_signoff"], "BOOLEAN", "client_tpi_signoff")
                except (ValueError, ArithmeticError):
                    continue
                if str(row["test_result"] or "").strip().casefold() == "pass" and signed == 1:
                    passing.add(row["spool_id"])
            references["qa_passed_signed_spools"] = passing

        if filename == "fabrication_sales_invoice.csv":
            cursor.execute(f"SELECT TRIM(invoice_number) AS invoice_number,COUNT(*) AS n FROM "
                           f"{shared.qualified(bronze_db, 'fabrication_sales_invoice_bronze')} "
                           "GROUP BY TRIM(invoice_number) HAVING COUNT(*)>1")
            references["duplicate_invoice_numbers"] = {row["invoice_number"] for row in cursor.fetchall()}
            cursor.execute(f"SELECT job_order_id,diameter_inches_billed,TRIM(invoice_number) AS invoice_number FROM "
                           f"{shared.qualified(bronze_db, 'fabrication_sales_invoice_bronze')}")
            totals: dict[str, Any] = {}
            for row in cursor.fetchall():
                if row["job_order_id"] is None or row["invoice_number"] in references["duplicate_invoice_numbers"]:
                    continue
                try:
                    value = transform.transform_value(row["diameter_inches_billed"], "DECIMAL(10,2)", "diameter_inches_billed")
                except (ValueError, ArithmeticError, OverflowError):
                    continue
                totals[row["job_order_id"]] = totals.get(row["job_order_id"], 0) + value
            references["billed_diameter_totals"] = totals
    return references


def _save_state(cursor, control_db: str, source: str, target: str, batch_id: str,
                offset: int, total: int, status: str, version: str, error: str | None = None) -> None:
    cursor.execute(
        f"""INSERT INTO {shared.qualified(control_db, 'etl_silver_load_state')}
        (source_table,target_table,last_batch_id,last_committed_offset,snapshot_row_count,
         load_status,transformation_version,updated_at,last_error_message)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE target_table=VALUES(target_table),last_batch_id=VALUES(last_batch_id),
        last_committed_offset=VALUES(last_committed_offset),snapshot_row_count=VALUES(snapshot_row_count),
        load_status=VALUES(load_status),transformation_version=VALUES(transformation_version),
        updated_at=VALUES(updated_at),last_error_message=VALUES(last_error_message)""",
        (source, target, batch_id, offset, total, status, version, shared.utcnow(), error),
    )


def _preflight(connection, bronze_db: str, source: str, columns, keys, filename, transform, references=None):
    derived = set(getattr(transform, "DERIVED_COLUMNS", {}).get(filename, ()))
    source_columns = [column for column in columns if column["column_name"] not in derived]
    key_sql = ",".join(shared.quote_identifier(key) for key in keys)
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT {key_sql},COUNT(*) AS n FROM {shared.qualified(bronze_db, source)} "
            f"GROUP BY {key_sql} HAVING COUNT(*)>1"
        )
        groups = cursor.fetchall()
        duplicate_count = sum(int(row["n"]) - 1 for row in groups)
        conflicting = set()
        latest_survivors = {}
        fields = ",".join(shared.quote_identifier(col["column_name"]) for col in source_columns)
        if Path(filename).stem == "pipe_spool_tracking_lines":
            fields += ",`_ingested_at`,`_load_id`"
        where = " AND ".join(f"{shared.quote_identifier(key)}=%s" for key in keys)
        for group in groups:
            cursor.execute(
                f"SELECT {fields} FROM {shared.qualified(bronze_db, source)} WHERE {where}",
                tuple(group[key] for key in keys),
            )
            rows = cursor.fetchall()
            if Path(filename).stem == "pipe_spool_tracking_lines":
                candidates = []
                for raw in rows:
                    row_hash = shared.canonical_hash(raw, source_columns)
                    rank = (raw.get("_ingested_at"), str(raw.get("_load_id") or ""), row_hash)
                    candidates.append((rank, row_hash))
                if candidates:
                    rank, row_hash = max(candidates, key=lambda item: item[0])
                    latest_survivors[tuple(group[key] for key in keys)] = (rank[0], rank[1], row_hash)
                continue
            hashes = set()
            for raw in rows:
                values, _ = _normalize(raw, filename, columns, keys, transform, references)
                if values is not None:
                    hashes.add(shared.canonical_hash(values, columns))
            if len(hashes) > 1:
                conflicting.add(tuple(group[key] for key in keys))
        return duplicate_count, conflicting, latest_survivors


def _load_entity(connection, batch_id, filename, columns, transform, bronze_db, silver_db,
                  control_db, chunk_size, resume, dry_run, logger):
    source, target = _target(transform, filename)
    # Source tables such as client_master_bronze are shared; scope their
    # checkpoint key by division so each independent loader resumes correctly.
    state_source = f"{transform.TARGET_PREFIX}:{source}"
    keys = _key(filename, columns, transform)
    # Validate the deployed Bronze schema before creating or changing the Silver target.
    derived = set(getattr(transform, "DERIVED_COLUMNS", {}).get(filename, ()))
    source_columns = [column for column in columns if column["column_name"] not in derived]
    expected = {col["column_name"] for col in source_columns} | {
        "_source_file_name", "_source_system", "_division_name", "_load_id", "_ingested_at"
    }
    with connection.cursor() as cursor:
        cursor.execute("SELECT COLUMN_NAME FROM information_schema.columns WHERE table_schema=%s AND table_name=%s", (bronze_db, source))
        actual = {row["COLUMN_NAME"] for row in cursor.fetchall()}
    if not actual:
        raise ValueError(f"Bronze source table not found: {bronze_db}.{source}")
    if expected - actual:
        raise ValueError(f"Bronze schema drift in {source}; missing columns: {sorted(expected-actual)}")
    references = _load_references(connection, filename, transform, bronze_db, silver_db)
    duplicate_keys, conflicting, latest_survivors = _preflight(
        connection, bronze_db, source, columns, keys, filename, transform, references)
    if not dry_run:
        _sync_configured_target_types(connection, silver_db, target, columns, keys)
        shared.verify_target_table(connection, silver_db, target, columns, keys)
    with connection.cursor() as cursor:
        cursor.execute(f"SELECT COUNT(*) AS n FROM {shared.qualified(bronze_db, source)}")
        total_rows = int(cursor.fetchone()["n"])
        state = None
        if resume and not dry_run:
            cursor.execute(f"SELECT * FROM {shared.qualified(control_db, 'etl_silver_load_state')} WHERE source_table=%s", (state_source,))
            state = cursor.fetchone()
    offset = 0
    latest_spool_mode = Path(filename).stem == "pipe_spool_tracking_lines"
    if state and state["load_status"] in {"FAILED", "RUNNING"} and not latest_spool_mode:
        if int(state["snapshot_row_count"]) != total_rows:
            raise ValueError(f"Cannot resume {source}: Bronze row count changed; run without --resume")
        if state["transformation_version"] == transform.TRANSFORMATION_VERSION:
            offset = int(state["last_committed_offset"])
    counts = {"rows_scanned": 0, "rows_inserted": 0, "rows_updated": 0, "rows_unchanged": 0,
              "source_duplicate_rows": 0, "rows_rejected": 0, "rows_warned": 0,
              "duplicate_keys": duplicate_keys}
    field_names = [col["column_name"] for col in columns]
    selected = [col["column_name"] for col in source_columns] + ["_source_file_name", "_source_system", "_division_name", "_load_id", "_ingested_at"]
    order = list(dict.fromkeys(["_ingested_at", "_load_id", *keys]))
    order_sql = ",".join(shared.quote_identifier(name) for name in order)
    seen = set()
    latest_seen = set()
    if offset and not latest_spool_mode:
        with connection.cursor() as cursor:
            cursor.execute(
                f"SELECT DISTINCT {','.join(shared.quote_identifier(key) for key in keys)} FROM "
                f"(SELECT {','.join(shared.quote_identifier(key) for key in keys)} FROM {shared.qualified(bronze_db, source)} "
                f"ORDER BY {order_sql} LIMIT %s) prior_rows", (offset,),
            )
            seen.update(tuple(row[key] for key in keys) for row in cursor.fetchall())
    while offset < total_rows:
        with connection.cursor() as cursor:
            cursor.execute(
                f"SELECT {','.join(shared.quote_identifier(name) for name in selected)} "
                f"FROM {shared.qualified(bronze_db, source)} ORDER BY {order_sql} LIMIT %s OFFSET %s",
                (chunk_size, offset),
            )
            rows = cursor.fetchall()
        if not rows:
            break
        before = counts.copy()
        rejected = []
        warned = []
        accepted = []
        for raw in rows:
            counts["rows_scanned"] += 1
            key = tuple(raw.get(name) for name in keys)
            if latest_spool_mode and key in latest_survivors:
                token = (raw.get("_ingested_at"), str(raw.get("_load_id") or ""),
                         shared.canonical_hash(raw, source_columns))
                if token != latest_survivors[key] or key in latest_seen:
                    rejected.append((raw, "DUPLICATE_SUPERSEDED", "INFO", "older duplicate spool row; latest ingested row retained"))
                    counts["source_duplicate_rows"] += 1
                    continue
                latest_seen.add(key)
            elif latest_spool_mode and key in latest_seen:
                rejected.append((raw, "DUPLICATE_SUPERSEDED", "INFO", "older duplicate spool row; latest ingested row retained"))
                counts["source_duplicate_rows"] += 1
                continue
            elif latest_spool_mode:
                latest_seen.add(key)
            if key in conflicting:
                rejected.append((raw, "DUPLICATE_CONFLICT", "ERROR", "same business key has different normalized values"))
                counts["source_duplicate_rows"] += 1
                counts["rows_rejected"] += 1
                continue
            values, findings = _normalize(raw, filename, columns, keys, transform, references)
            for rule_id, severity, reason in findings:
                (rejected if severity in {"ERROR", "CRITICAL"} else warned).append((raw, rule_id, severity, reason))
                if severity not in {"ERROR", "CRITICAL"}:
                    counts["rows_warned"] += 1
            if values is None:
                counts["rows_rejected"] += 1
            else:
                accepted.append((raw, values, shared.canonical_hash(values, columns)))
        if not dry_run:
            connection.begin()
            try:
                with connection.cursor() as cursor:
                    for raw, rule_id, severity, reason in rejected + warned:
                        shared.write_reject(cursor, control_db, batch_id, source, target, raw, keys, rule_id, severity, reason)
                    for raw, values, row_hash in accepted:
                        key = tuple(values[k] for k in keys)
                        if not latest_spool_mode and key in seen:
                            counts["source_duplicate_rows"] += 1
                            counts["rows_rejected"] += 1
                            shared.write_reject(cursor, control_db, batch_id, source, target, raw, keys,
                                                "DUPLICATE_EXACT", "ERROR", "additional identical business-key row")
                            continue
                        seen.add(key)
                        key_where = " AND ".join(f"{shared.quote_identifier(k)}=%s" for k in keys)
                        cursor.execute(f"SELECT row_hash FROM {shared.qualified(silver_db, target)} WHERE {key_where}", key)
                        existing = cursor.fetchone()
                        if existing and existing["row_hash"] == row_hash:
                            counts["rows_unchanged"] += 1
                            continue
                        now = shared.utcnow()
                        insert_columns = field_names + ["ingested_at", "updated_at", "source_table", "row_hash"]
                        insert_values = [values.get(name) for name in field_names] + [now, now, source, row_hash]
                        if not existing:
                            sql = (f"INSERT INTO {shared.qualified(silver_db, target)} "
                                   f"({','.join(shared.quote_identifier(name) for name in insert_columns)}) "
                                   f"VALUES ({','.join(['%s']*len(insert_columns))})")
                            cursor.execute(sql, insert_values)
                            counts["rows_inserted"] += 1
                        else:
                            changed_columns = [name for name in field_names if name not in keys]
                            assignments = [f"{shared.quote_identifier(name)}=%s" for name in changed_columns]
                            assignments += ["`updated_at`=%s", "`row_hash`=%s", "`source_table`=%s"]
                            update_values = [values.get(name) for name in changed_columns]
                            update_values += [now, row_hash, source, *key]
                            cursor.execute(
                                f"UPDATE {shared.qualified(silver_db, target)} SET {','.join(assignments)} "
                                f"WHERE {key_where}", update_values)
                            counts["rows_updated"] += 1
                    next_offset = offset + len(rows)
                    _save_state(cursor, control_db, state_source, target, batch_id, next_offset, total_rows,
                                "RUNNING", transform.TRANSFORMATION_VERSION)
                    cursor.execute(
                        f"UPDATE {shared.qualified(control_db, 'etl_silver_entity_log')} SET "
                        "rows_scanned=rows_scanned+%s,rows_inserted=rows_inserted+%s,rows_updated=rows_updated+%s,"
                        "rows_unchanged=rows_unchanged+%s,source_duplicate_rows=source_duplicate_rows+%s,"
                        "rows_rejected=rows_rejected+%s,rows_warned=rows_warned+%s "
                        "WHERE batch_id=%s AND source_table=%s AND entity_status='RUNNING'",
                        (len(rows), counts['rows_inserted']-before['rows_inserted'], counts['rows_updated']-before['rows_updated'],
                         counts['rows_unchanged']-before['rows_unchanged'], counts['source_duplicate_rows']-before['source_duplicate_rows'],
                         counts['rows_rejected']-before['rows_rejected'], counts['rows_warned']-before['rows_warned'], batch_id, source),
                    )
                connection.commit()
            except Exception:
                connection.rollback()
                raise
        else:
            for raw, values, _ in accepted:
                key = tuple(values[k] for k in keys)
                if not latest_spool_mode and key in seen:
                    counts["source_duplicate_rows"] += 1
                    counts["rows_rejected"] += 1
                else:
                    seen.add(key)
            next_offset = offset + len(rows)
        offset = next_offset
        logger.info("%s scanned through %d/%d rows", source, offset, total_rows)
    if not dry_run:
        with connection.cursor() as cursor:
            _save_state(cursor, control_db, state_source, target, batch_id, offset, total_rows,
                        "SUCCESS", transform.TRANSFORMATION_VERSION)
        connection.commit()
    return counts


def run_division(division_key: str, transform, argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=f"Load {transform.DIVISION_NAME} Bronze tables into Silver.")
    parser.add_argument("--entity", action="append")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--chunk-size", type=int, default=5000)
    args = parser.parse_args(argv)
    if args.chunk_size < 1:
        raise ValueError("--chunk-size must be positive")
    load_dotenv()
    division = get_division(division_key)
    settings = Settings.load(division=division.key)
    bronze_db = os.getenv("BRONZE_DB_NAME", settings.db_name or "bronze")
    silver_db = os.getenv("SILVER_DB_NAME", "silver")
    control_db = os.getenv("SILVER_STAGING_DB_NAME", "silver_stagging")
    dictionary = _dictionary(division, settings.source_root / division.dictionary_filename, transform)
    selected = set(args.entity or [])
    filenames = [name for name in transform.LOAD_ORDER if not selected or name in selected or Path(name).stem in selected]
    unknown = selected - set(division.source_files) - {Path(name).stem for name in division.source_files}
    if unknown:
        raise ValueError(f"Unknown {division.short_label} entities: {sorted(unknown)}")
    for name in (bronze_db, silver_db, control_db):
        shared.quote_identifier(name)
    logger = logging.getLogger(f"raqwani_etl.silver.{division.key}")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        logger.addHandler(logging.StreamHandler())
    connection = pymysql.connect(host=settings.db_host, port=settings.db_port, user=settings.db_user,
                                 password=settings.db_password, charset="utf8mb4", autocommit=False,
                                 cursorclass=DictCursor)
    batch_id = str(uuid.uuid4())
    totals = {name: 0 for name in ("rows_scanned", "rows_inserted", "rows_updated", "rows_unchanged",
                                    "source_duplicate_rows", "rows_rejected", "rows_warned")}
    failed = False
    succeeded_entities = 0
    failed_entities = 0
    attempted_entities = 0
    try:
        if not args.dry_run:
            shared.verify_schema(connection, silver_db, ())
            shared.verify_schema(connection, control_db, (
                "etl_silver_batch_log", "etl_silver_entity_log", "etl_silver_reject_log",
                "etl_silver_error_log", "etl_silver_load_state",
            ))
            with connection.cursor() as cursor:
                cursor.execute(f"INSERT INTO {shared.qualified(control_db, 'etl_silver_batch_log')} "
                               "(batch_id,pipeline_name,division_name,load_mode,batch_status,start_time,entities_total) "
                               "VALUES (%s,%s,%s,%s,'RUNNING',%s,%s)",
                               (batch_id, f"{division.key}_bronze_to_silver", division.division_name,
                                "RESUME" if args.resume else "FULL_SCAN", shared.utcnow(), len(filenames)))
            connection.commit()
        for filename in filenames:
            attempted_entities += 1
            source, target = _target(transform, filename)
            started = shared.utcnow()
            if not args.dry_run:
                with connection.cursor() as cursor:
                    cursor.execute(f"INSERT INTO {shared.qualified(control_db, 'etl_silver_entity_log')} "
                                   "(batch_id,source_table,target_table,entity_status,start_time) "
                                   "VALUES (%s,%s,%s,'RUNNING',%s)", (batch_id, source, target, started))
                connection.commit()
            try:
                if filename not in dictionary:
                    raise ValueError(f"No dictionary/supplemental schema for {filename}")
                counts = _load_entity(connection, batch_id, filename, dictionary[filename], transform,
                                      bronze_db, silver_db, control_db, args.chunk_size, args.resume,
                                      args.dry_run, logger)
            except Exception as exc:
                failed = True
                failed_entities += 1
                logger.exception("Silver entity failed: %s", source)
                if not args.dry_run:
                    connection.rollback()
                    with connection.cursor() as cursor:
                        cursor.execute(f"INSERT INTO {shared.qualified(control_db, 'etl_silver_error_log')} "
                                       "(batch_id,source_table,error_category,error_message,stack_trace,occurred_at) "
                                       "VALUES (%s,%s,'ENTITY_LOAD',%s,%s,%s)",
                                       (batch_id, source, str(exc)[:60000], traceback.format_exc(), shared.utcnow()))
                        cursor.execute(f"UPDATE {shared.qualified(control_db, 'etl_silver_entity_log')} "
                                       "SET entity_status='FAILED',end_time=%s,error_message=%s "
                                       "WHERE batch_id=%s AND source_table=%s",
                                       (shared.utcnow(), str(exc)[:60000], batch_id, source))
                    connection.commit()
                break
            for name in totals:
                totals[name] += int(counts.get(name, 0))
            succeeded_entities += 1
            if not args.dry_run:
                with connection.cursor() as cursor:
                    cursor.execute(f"UPDATE {shared.qualified(control_db, 'etl_silver_entity_log')} "
                                   "SET entity_status='SUCCESS',duplicate_keys=%s,end_time=%s "
                                   "WHERE batch_id=%s AND source_table=%s",
                                   (counts['duplicate_keys'], shared.utcnow(), batch_id, source))
                connection.commit()
        if not args.dry_run:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT COALESCE(SUM(rows_scanned),0) AS rows_scanned,"
                    "COALESCE(SUM(rows_inserted),0) AS rows_inserted,"
                    "COALESCE(SUM(rows_updated),0) AS rows_updated,"
                    "COALESCE(SUM(rows_unchanged),0) AS rows_unchanged,"
                    "COALESCE(SUM(source_duplicate_rows),0) AS source_duplicate_rows,"
                    "COALESCE(SUM(rows_rejected),0) AS rows_rejected,"
                    "COALESCE(SUM(rows_warned),0) AS rows_warned "
                    f"FROM {shared.qualified(control_db, 'etl_silver_entity_log')} WHERE batch_id=%s",
                    (batch_id,),
                )
                persisted_totals = cursor.fetchone()
                totals.update({name: int(persisted_totals[name]) for name in totals})
                cursor.execute(f"UPDATE {shared.qualified(control_db, 'etl_silver_batch_log')} SET "
                               "end_time=%s,batch_status=%s,entities_total=%s,entities_succeeded=%s,entities_failed=%s,"
                               "rows_scanned=%s,rows_inserted=%s,rows_updated=%s,rows_unchanged=%s,source_duplicate_rows=%s,"
                               "rows_rejected=%s,rows_warned=%s WHERE batch_id=%s",
                               (shared.utcnow(), "FAILED" if failed else "SUCCESS", attempted_entities,
                                succeeded_entities, failed_entities, totals['rows_scanned'], totals['rows_inserted'],
                                totals['rows_updated'], totals['rows_unchanged'], totals['source_duplicate_rows'],
                                totals['rows_rejected'], totals['rows_warned'], batch_id))
            connection.commit()
        logger.info("%s Silver batch %s: %s; totals=%s", division.short_label, batch_id,
                    "FAILED" if failed else "SUCCESS", totals)
        return int(failed)
    finally:
        connection.close()
