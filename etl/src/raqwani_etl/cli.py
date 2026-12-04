"""Command line runner for Raqwani division Bronze ingestion."""
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import uuid

import pymysql
from pymysql.cursors import DictCursor

from raqwani_etl.auditing.batch_logger import configure_logging
from raqwani_etl.alerting.email_alerts import send_failure_alert
from raqwani_etl.auditing.load_state import audit_table, ensure_audit_tables, get_state
from raqwani_etl.config.settings import Settings
from raqwani_etl.divisions import DivisionConfig
from raqwani_etl.extraction.csv_reader import read_batches, read_header
from raqwani_etl.extraction.source_discovery import discover_sources
from raqwani_etl.loading.bronze_loader import ensure_bronze_table, insert_batch


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def load_dictionary(path: Path, division: DivisionConfig | None = None) -> dict[str, list[dict]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream))
    result: dict[str, list[dict]] = {}
    for record in records:
        result.setdefault(record["table_name"], []).append(record)

    if division is not None:
        for table_name, extra_columns in division.supplemental_columns.items():
            existing = result.setdefault(table_name, [])
            existing_names = {col["column_name"] for col in existing}
            for column in extra_columns:
                if column["column_name"] not in existing_names:
                    resolved = dict(column)
                    position = resolved.pop("position", None)
                    if position is None:
                        existing.append(resolved)
                    else:
                        existing.insert(int(position), resolved)
        for table_name, entity_columns in division.supplemental_entities.items():
            result.setdefault(table_name, [dict(col) for col in entity_columns])

    return result


def count_rows(path: Path) -> int:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return sum(1 for _ in csv.reader(stream)) - 1


def set_state(
    cursor,
    database,
    source_file_name,
    source_system,
    target,
    run_id,
    status,
    last_batch_number,
    last_row,
    error=None,
):
    cursor.execute(
        f"""INSERT INTO {audit_table('etl_load_state', database)}
        (source_file_name,source_system,target_table_name,last_batch_id,
         last_successful_batch_number,last_successful_row,load_status,updated_at,last_error_message)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE last_batch_id=VALUES(last_batch_id),
          last_successful_batch_number=VALUES(last_successful_batch_number),
          last_successful_row=VALUES(last_successful_row),load_status=VALUES(load_status),
          updated_at=VALUES(updated_at),last_error_message=VALUES(last_error_message)""",
        (source_file_name, source_system, target, run_id, last_batch_number, last_row, status, utcnow(), error),
    )


def write_control(cursor, settings, batch_id, load_id, control_name,
                  status, expected, actual, message):
    cursor.execute(
        f"INSERT INTO {audit_table('etl_control_log', settings.audit_db_name)} "
        "(batch_id,load_id,control_name,control_status,expected_value,actual_value,message,checked_at) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
        (batch_id, load_id, control_name, status, expected, actual, message, utcnow()),
    )


def archive_file(source: Path, processed_root: Path) -> Path:
    """Move a loaded source to processed storage with its UTC load timestamp."""
    processed_root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    destination = processed_root / f"{source.stem}__{stamp}{source.suffix}"

    # Never replace an existing Bronze archive, even on a repeated timestamp.
    sequence = 1
    while destination.exists():
        destination = processed_root / f"{source.stem}__{stamp}_{sequence}{source.suffix}"
        sequence += 1
    source.rename(destination)
    return destination


def process_file(connection, run_id: str, source: Path, dictionary: dict,
                 settings: Settings, logger):
    division = settings.division
    target = source.stem + "_bronze"
    source_name = source.name
    columns = dictionary.get(source_name)
    if not columns:
        raise ValueError(f"No {division.short_label} dictionary entity for {source_name}")
    expected = [col["column_name"] for col in columns]
    header = read_header(source)
    if header != expected:
        raise ValueError(
            f"CSV header does not match {division.short_label} dictionary for {source_name}: {header!r}"
        )

    ensure_bronze_table(connection, target, columns)
    total_rows = count_rows(source)
    started = utcnow()
    with connection.cursor() as cursor:
        state = get_state(
            cursor, source_name, division.source_system + ":" + division.key,
            target, settings.audit_db_name,
        )
        if state:
            last_batch = int(state["last_successful_batch_number"])
            last_row = int(state["last_successful_row"])
        else:
            last_batch, last_row = 0, 0
        cursor.execute(
            f"INSERT INTO {audit_table('etl_load_detail', settings.audit_db_name)} "
            "(batch_id,source_file_name,target_table_name,source_row_count,inserted_row_count,"
            "last_successful_batch_number,load_status,start_time) "
            "VALUES (%s,%s,%s,%s,0,%s,'RUNNING',%s)",
            (run_id, source_name, target, total_rows, last_batch, started),
        )
        load_id = cursor.lastrowid
        set_state(
            cursor,
            settings.audit_db_name,
            source_name,
            division.source_system + ":" + division.key,
            target,
            run_id,
            "in_progress",
            last_batch,
            last_row,
        )
        write_control(
            cursor,
            settings,
            run_id,
            load_id,
            "CSV_HEADER",
            "SUCCESS",
            ",".join(expected),
            ",".join(header),
            f"CSV header matches {division.short_label} dictionary",
        )
    connection.commit()

    logger.info("%s: resume after source row %d", source_name, last_row)
    rows_this_run = 0
    batches_this_run = 0
    batches_failed_this_run = 0
    try:
        for batch_number, rows in read_batches(source, settings.chunk_size, last_row):
            first_row = last_row + 1
            try:
                connection.begin()
                with connection.cursor() as cursor:
                    insert_batch(
                        cursor,
                        target,
                        columns,
                        rows,
                        source_name,
                        load_id,
                        division_name=division.division_name,
                        source_system=division.source_system,
                    )
                    write_control(
                        cursor, settings, run_id, load_id,
                        f"BATCH_{batch_number}", "SUCCESS", str(settings.chunk_size),
                        str(len(rows)), f"Committed source rows {first_row}-{first_row + len(rows) - 1}",
                    )
                    last_row += len(rows)
                    rows_this_run += len(rows)
                    batches_this_run += 1
                    last_batch = batch_number
                    set_state(
                        cursor,
                        settings.audit_db_name,
                        source_name,
                        division.source_system + ":" + division.key,
                        target,
                        run_id,
                        "in_progress",
                        last_batch,
                        last_row,
                    )
                    cursor.execute(
                        f"UPDATE {audit_table('etl_load_detail', settings.audit_db_name)} "
                        "SET inserted_row_count=inserted_row_count+%s,last_successful_batch_number=%s WHERE load_id=%s",
                        (len(rows), last_batch, load_id),
                    )
                connection.commit()
                logger.info("%s batch %d SUCCESS (%d rows)", source_name, batch_number, len(rows))
            except Exception as exc:
                connection.rollback()
                message = str(exc)[:60000]
                failed_at = utcnow()
                with connection.cursor() as cursor:
                    write_control(
                        cursor, settings, run_id, load_id,
                        f"BATCH_{batch_number}", "FAILED", str(settings.chunk_size),
                        str(len(rows)), message,
                    )
                    set_state(
                        cursor,
                        settings.audit_db_name,
                        source_name,
                        division.source_system + ":" + division.key,
                        target,
                        run_id,
                        "failed",
                        last_batch,
                        last_row,
                        message,
                    )
                    cursor.execute(
                        f"UPDATE {audit_table('etl_load_detail', settings.audit_db_name)} "
                        "SET load_status='FAILED',failed_batch_number=%s,end_time=%s,error_message=%s WHERE load_id=%s",
                        (batch_number, failed_at, message, load_id),
                    )
                connection.commit()
                logger.exception("%s batch %d FAILED", source_name, batch_number)
                batches_failed_this_run += 1
                return {"ok": False, "rows": rows_this_run, "batches": batches_this_run,
                        "batches_failed": batches_failed_this_run,
                        "resumed_from": last_row + 1,
                        "error": f"{source_name} batch {batch_number}: {message}"}

        # Successful data checkpoint is durable before attempting the filesystem move.
        with connection.cursor() as cursor:
            set_state(
                cursor,
                settings.audit_db_name,
                source_name,
                division.source_system + ":" + division.key,
                target,
                run_id,
                "in_progress",
                last_batch,
                last_row,
            )
        connection.commit()
        try:
            archived = archive_file(source, settings.processed_root)
        except Exception as exc:
            message = f"Archive failed: {exc}"[:60000]
            with connection.cursor() as cursor:
                set_state(
                    cursor,
                    settings.audit_db_name,
                    source_name,
                    division.source_system + ":" + division.key,
                    target,
                    run_id,
                    "archive_failed",
                    last_batch,
                    last_row,
                    message,
                )
                cursor.execute(
                    f"UPDATE {audit_table('etl_load_detail', settings.audit_db_name)} "
                    "SET load_status='ARCHIVE_FAILED',end_time=%s,error_message=%s WHERE load_id=%s",
                    (utcnow(), message, load_id),
                )
            connection.commit()
            logger.exception("%s archive failed", source_name)
            return {"ok": False, "rows": rows_this_run, "batches": batches_this_run,
                    "batches_failed": batches_failed_this_run,
                    "resumed_from": last_row + 1, "error": message}

        with connection.cursor() as cursor:
            write_control(cursor, settings, run_id, load_id, "ARCHIVE", "SUCCESS",
                          str(source), str(archived), "Moved completed source CSV to processed_data")
            set_state(
                cursor,
                settings.audit_db_name,
                source_name,
                division.source_system + ":" + division.key,
                target,
                run_id,
                "success",
                last_batch,
                last_row,
            )
            cursor.execute(
                f"UPDATE {audit_table('etl_load_detail', settings.audit_db_name)} "
                "SET load_status='SUCCESS',end_time=%s WHERE load_id=%s",
                (utcnow(), load_id),
            )
        connection.commit()
        logger.info("%s archived to %s", source_name, archived)
        return {"ok": True, "rows": rows_this_run, "batches": batches_this_run,
                "batches_failed": batches_failed_this_run,
                "resumed_from": last_row - rows_this_run + 1, "error": None}
    except Exception as exc:
        connection.rollback()
        message = str(exc)[:60000]
        with connection.cursor() as cursor:
            set_state(
                cursor,
                settings.audit_db_name,
                source_name,
                division.source_system + ":" + division.key,
                target,
                run_id,
                "failed",
                last_batch,
                last_row,
                message,
            )
            cursor.execute(
                f"UPDATE {audit_table('etl_load_detail', settings.audit_db_name)} "
                "SET load_status='FAILED',end_time=%s,error_message=%s WHERE load_id=%s",
                (utcnow(), message, load_id),
            )
        connection.commit()
        logger.exception("%s failed", source_name)
        return {"ok": False, "rows": rows_this_run, "batches": batches_this_run,
                "batches_failed": batches_failed_this_run,
                "resumed_from": last_row + 1, "error": message}


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Raqwani Bronze ETL ingestion for a division.")
    parser.add_argument(
        "--division",
        default=None,
        help=("Division key to run (metro_construction, ecotech, heavy_equipment_rental, "
              "healthcare_medical_supplies, trading, or piping_fabrication)."),
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None, default_division: str | None = None) -> int:
    args = _parse_args(argv)
    settings = Settings.load(division=args.division or default_division)
    division = settings.division
    if settings.chunk_size != 5000:
        raise ValueError(f"The approved {division.short_label} ingestion batch size is fixed at 5000 rows")
    logger = configure_logging(Path("logs"), division.log_filename)
    sources = discover_sources(settings.source_root, division.source_files)
    dictionary = load_dictionary(settings.source_root / division.dictionary_filename, division)
    connection = pymysql.connect(
        host=settings.db_host, port=settings.db_port, user=settings.db_user,
        password=settings.db_password, database=settings.db_name,
        charset="utf8mb4", autocommit=False, cursorclass=DictCursor,
    )
    run_id = str(uuid.uuid4())
    run_started = utcnow()
    outcomes = []
    try:
        ensure_audit_tables(connection, settings.audit_db_name)
        missing_unprocessed = []
        with connection.cursor() as cursor:
            for name in division.source_files:
                if (settings.source_root / name).is_file():
                    continue
                state = get_state(
                    cursor,
                    name,
                    division.source_system + ":" + division.key,
                    Path(name).stem + "_bronze",
                    settings.audit_db_name,
                )
                if not state or state["load_status"] != "success":
                    missing_unprocessed.append(name)
        if missing_unprocessed:
            raise FileNotFoundError(
                f"Configured {division.short_label} source files are missing and have no completed checkpoint: "
                + ", ".join(missing_unprocessed)
            )
        with connection.cursor() as cursor:
            cursor.execute(
                f"INSERT INTO {audit_table('etl_batch_logs', settings.audit_db_name)} "
                "(batch_id,pipeline_name,division_name,source_system,start_time,batch_status,files_total,created_at) "
                "VALUES (%s,%s,%s,%s,%s,'RUNNING',%s,%s)",
                (
                    run_id,
                    division.pipeline_name,
                    division.division_name,
                    division.source_system,
                    run_started,
                    len(sources),
                    run_started,
                ),
            )
        connection.commit()
        for source in sources:
            outcomes.append(process_file(connection, run_id, source, dictionary, settings, logger))
        failed = [outcome for outcome in outcomes if not outcome["ok"]]
        failure_errors = [outcome["error"] for outcome in failed if outcome.get("error")]
        with connection.cursor() as cursor:
            cursor.execute(
                f"UPDATE {audit_table('etl_batch_logs', settings.audit_db_name)} "
                "SET end_time=%s,batch_status=%s,files_succeeded=%s,files_failed=%s,error_message=%s "
                "WHERE batch_id=%s",
                (utcnow(), "FAILED" if failed else "SUCCESS", len(outcomes)-len(failed), len(failed),
                 "\n".join(x["error"] for x in failed)[:60000] or None, run_id),
            )
        connection.commit()
        logger.info("Run %s %s", run_id, "FAILED" if failed else "SUCCESS")
        if failed:
            send_failure_alert(settings, run_id, failure_errors, logger)
        return 1 if failed else 0
    except Exception as exc:
        connection.rollback()
        logger.exception("Pipeline run failed")
        send_failure_alert(settings, run_id, [str(exc)[:60000]], logger)
        with connection.cursor() as cursor:
            cursor.execute(
                f"UPDATE {audit_table('etl_batch_logs', settings.audit_db_name)} "
                "SET end_time=%s,batch_status='FAILED',error_message=%s WHERE batch_id=%s",
                (utcnow(), str(exc)[:60000], run_id),
            )
        connection.commit()
        return 1
    finally:
        connection.close()


def main_ecotech() -> int:
    return main(default_division="ecotech")


def main_heavy_equipment_rental() -> int:
    return main(default_division="heavy_equipment_rental")


def main_healthcare_medical_supplies() -> int:
    return main(default_division="healthcare_medical_supplies")


def main_trading() -> int:
    return main(default_division="trading")


def main_piping_fabrication() -> int:
    return main(default_division="piping_fabrication")


if __name__ == "__main__":
    raise SystemExit(main())
