"""Shared execution mechanics for the separately configured division pipelines."""

from __future__ import annotations

import argparse
import csv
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
from raqwani_etl.silver import metro as shared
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
    for filename, overrides in getattr(transform, "COLUMN_TYPE_OVERRIDES", {}).items():
        by_name = {column["column_name"]: column for column in grouped.get(filename, [])}
        for column_name, data_type in overrides.items():
            if column_name not in by_name:
                raise ValueError(f"Silver type override references unknown column {filename}.{column_name}")
            by_name[column_name]["data_type"] = data_type
    for filename, columns in SHARED_MASTER_COLUMNS.items():
        merged = [dict(column) for column in columns]
        known = {column["column_name"] for column in merged}
        for extra in extras_by_file.get(filename, ()):
            if extra["column_name"] not in known:
                position = int(extra.get("position", len(merged) + 1)) - 1
                merged.insert(max(0, min(position, len(merged))), dict(extra))
                known.add(extra["column_name"])
        source_only = getattr(transform, "SOURCE_ONLY_COLUMNS", {}).get(filename, set())
        merged = [column for column in merged if column["column_name"] not in source_only]
        grouped[filename] = merged
    for filename, source_only in getattr(transform, "SOURCE_ONLY_COLUMNS", {}).items():
        if filename in grouped and filename not in SHARED_MASTER_COLUMNS:
            grouped[filename] = [
                column for column in grouped[filename]
                if column["column_name"] not in source_only
            ]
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


def _normalize(raw: dict[str, Any], filename: str, columns: list[dict[str, str]], keys: tuple[str, ...], transform):
    values: dict[str, Any] = {}
    findings: list[tuple[str, str, str]] = []
    for column in columns:
        name = column["column_name"]
        try:
            value = transform.transform_value(raw.get(name), column["data_type"], name)
        except (ValueError, ArithmeticError, OverflowError) as exc:
            findings.append(("TYPE_CONVERSION", "ERROR", f"{name}: {exc}"))
            continue
        if value is None and column["is_nullable"].strip().upper() != "YES":
            findings.append(("REQUIRED_VALUE", "ERROR", f"required column {name} is empty"))
        if name in keys and isinstance(value, str):
            match = re.fullmatch(r"VARCHAR\((\d+)\)", shared.target_column_type(column, True))
            if match and len(value) > int(match.group(1)):
                findings.append(("BUSINESS_KEY_TOO_LONG", "ERROR",
                                 f"{name} length {len(value)} exceeds Silver key capacity {match.group(1)}"))
        values[name] = value
    if any(
        values.get(name) is None
        or not str(values.get(name)).strip()
        or str(values.get(name)).strip().casefold() == "null"
        for name in keys
    ):
        findings.append(("BUSINESS_KEY_REQUIRED", "ERROR", f"missing business key: {', '.join(keys)}"))
    transform_row = getattr(transform, "transform_row", None)
    if transform_row:
        findings.extend(transform_row(values, raw, filename))
    values["__source_table"] = f"{Path(filename).stem}_bronze"
    findings.extend(transform.validate_row(values, filename))
    if any(severity == "ERROR" for _, severity, _ in findings):
        return None, findings
    return values, findings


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


def _preflight(connection, bronze_db: str, source: str, columns, keys, filename, transform):
    key_sql = ",".join(shared.quote_identifier(key) for key in keys)
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT {key_sql},COUNT(*) AS n FROM {shared.qualified(bronze_db, source)} "
            f"GROUP BY {key_sql} HAVING COUNT(*)>1"
        )
        groups = cursor.fetchall()
        duplicate_count = sum(int(row["n"]) - 1 for row in groups)
        conflicting = set()
        derived = getattr(transform, "DERIVED_COLUMNS", {}).get(filename, set())
        source_only = getattr(transform, "SOURCE_ONLY_COLUMNS", {}).get(filename, set())
        source_columns = list(dict.fromkeys(
            [col["column_name"] for col in columns if col["column_name"] not in derived]
            + list(source_only)
        ))
        fields = ",".join(shared.quote_identifier(name) for name in source_columns)
        where = " AND ".join(f"{shared.quote_identifier(key)}=%s" for key in keys)
        for group in groups:
            cursor.execute(
                f"SELECT {fields} FROM {shared.qualified(bronze_db, source)} WHERE {where}",
                tuple(group[key] for key in keys),
            )
            hashes = set()
            for raw in cursor.fetchall():
                values, _ = _normalize(raw, filename, columns, keys, transform)
                if values is not None:
                    hashes.add(shared.canonical_hash(values, columns))
            if len(hashes) > 1:
                conflicting.add(tuple(group[key] for key in keys))
        return duplicate_count, conflicting


def _load_entity(connection, batch_id, filename, columns, transform, bronze_db, silver_db,
                  control_db, chunk_size, resume, dry_run, logger):
    source, target = _target(transform, filename)
    # Source tables such as client_master_bronze are shared; scope their
    # checkpoint key by division so each independent loader resumes correctly.
    state_source = f"{transform.TARGET_PREFIX}:{source}"
    keys = _key(filename, columns, transform)
    # Validate the deployed Bronze schema before creating or changing the Silver target.
    derived = getattr(transform, "DERIVED_COLUMNS", {}).get(filename, set())
    source_only = getattr(transform, "SOURCE_ONLY_COLUMNS", {}).get(filename, set())
    expected = {col["column_name"] for col in columns if col["column_name"] not in derived} | {
        "_source_file_name", "_source_system", "_division_name", "_load_id", "_ingested_at"
    } | set(source_only)
    with connection.cursor() as cursor:
        cursor.execute("SELECT COLUMN_NAME FROM information_schema.columns WHERE table_schema=%s AND table_name=%s", (bronze_db, source))
        actual = {row["COLUMN_NAME"] for row in cursor.fetchall()}
    if not actual:
        raise ValueError(f"Bronze source table not found: {bronze_db}.{source}")
    if expected - actual:
        raise ValueError(f"Bronze schema drift in {source}; missing columns: {sorted(expected-actual)}")
    duplicate_keys, conflicting = _preflight(connection, bronze_db, source, columns, keys, filename, transform)
    if not dry_run:
        shared.verify_target_table(connection, silver_db, target, columns, keys)
    with connection.cursor() as cursor:
        cursor.execute(f"SELECT COUNT(*) AS n FROM {shared.qualified(bronze_db, source)}")
        total_rows = int(cursor.fetchone()["n"])
        state = None
        if resume and not dry_run:
            cursor.execute(f"SELECT * FROM {shared.qualified(control_db, 'etl_silver_load_state')} WHERE source_table=%s", (state_source,))
            state = cursor.fetchone()
    offset = 0
    if state and state["load_status"] in {"FAILED", "RUNNING"}:
        if int(state["snapshot_row_count"]) != total_rows:
            raise ValueError(f"Cannot resume {source}: Bronze row count changed; run without --resume")
        if state["transformation_version"] == transform.TRANSFORMATION_VERSION:
            offset = int(state["last_committed_offset"])
    counts = {"rows_scanned": 0, "rows_inserted": 0, "rows_updated": 0, "rows_unchanged": 0,
              "source_duplicate_rows": 0, "rows_rejected": 0, "rows_warned": 0,
              "duplicate_keys": duplicate_keys}
    field_names = [col["column_name"] for col in columns]
    source_field_names = list(dict.fromkeys(
        [name for name in field_names if name not in derived] + list(source_only)
    ))
    selected = source_field_names + ["_source_file_name", "_source_system", "_division_name", "_load_id", "_ingested_at"]
    order = list(dict.fromkeys(["_ingested_at", "_load_id", *keys]))
    order_sql = ",".join(shared.quote_identifier(name) for name in order)
    seen = set()
    if offset:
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
            if key in conflicting:
                rejected.append((raw, "DUPLICATE_CONFLICT", "ERROR", "same business key has different normalized values"))
                counts["source_duplicate_rows"] += 1
                counts["rows_rejected"] += 1
                continue
            values, findings = _normalize(raw, filename, columns, keys, transform)
            for rule_id, severity, reason in findings:
                (rejected if severity == "ERROR" else warned).append((raw, rule_id, severity, reason))
                if severity != "ERROR":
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
                        if key in seen:
                            counts["source_duplicate_rows"] += 1
                            counts["rows_rejected"] += 1
                            shared.write_reject(cursor, control_db, batch_id, source, target, raw, keys,
                                                "DUPLICATE_EXACT", "ERROR", "additional identical business-key row")
                            continue
                        seen.add(key)
                        key_where = " AND ".join(f"{shared.quote_identifier(k)}=%s" for k in keys)
                        cursor.execute(f"SELECT row_hash FROM {shared.qualified(silver_db, target)} WHERE {key_where}", key)
                        existing = cursor.fetchone()
                        now = shared.utcnow()
                        insert_columns = field_names + ["ingested_at", "updated_at", "source_table", "row_hash"]
                        insert_values = [values.get(name) for name in field_names] + [now, now, source, row_hash]
                        updates = [f"{shared.quote_identifier(name)}=VALUES({shared.quote_identifier(name)})" for name in field_names if name not in keys]
                        updates += ["`updated_at`=IF(`row_hash`<>VALUES(`row_hash`),VALUES(`updated_at`),`updated_at`)",
                                    "`row_hash`=VALUES(`row_hash`)", "`source_table`=VALUES(`source_table`)"]
                        sql = (f"INSERT INTO {shared.qualified(silver_db, target)} "
                               f"({','.join(shared.quote_identifier(name) for name in insert_columns)}) "
                               f"VALUES ({','.join(['%s']*len(insert_columns))}) ON DUPLICATE KEY UPDATE {','.join(updates)}")
                        cursor.execute(sql, insert_values)
                        if not existing:
                            counts["rows_inserted"] += 1
                        elif existing["row_hash"] == row_hash:
                            counts["rows_unchanged"] += 1
                        else:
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
                if key in seen:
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
