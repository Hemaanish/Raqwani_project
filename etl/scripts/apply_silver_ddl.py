"""Apply the checked-in Silver DDL using the same MySQL settings as the ETL."""

from pathlib import Path
import argparse
import re

import pymysql

from raqwani_etl.config.settings import Settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply checked-in Silver MySQL DDL.")
    parser.add_argument(
        "--metro-only", action="store_true",
        help="apply shared prerequisites plus Metro DDL, skipping other divisions",
    )
    parser.add_argument(
        "--trading-only", action="store_true",
        help="apply shared prerequisites plus Industrial Trading DDL, skipping other divisions",
    )
    args = parser.parse_args()
    if args.metro_only and args.trading_only:
        parser.error("choose only one of --metro-only or --trading-only")
    settings = Settings.load()
    sql_dir = Path(__file__).resolve().parents[1] / "sql" / "silver"
    scripts = sorted(sql_dir.glob("*.sql"), key=lambda path: path.name)
    if args.metro_only:
        metro_scripts = {
            "00_create_schemas.sql", "01_shared_master_tables.sql",
            "02_silver_staging_control_tables.sql", "03_shared_master_country_type.sql",
            "05_shared_client_active_boolean.sql",
            "04_widen_silver_transformation_version.sql", "50_metro_construction_tables.sql",
            "51_metro_notebook_transformations.sql", "52_metro_derived_columns_and_rules.sql",
            "53_metro_manpower_name_columns.sql", "54_metro_client_active_source_column.sql",
            "55_metro_metadata_column_order.sql", "56_metro_incremental_watermark.sql",
            "57_shared_project_site_manager_columns.sql",
        }
        missing = metro_scripts - {path.name for path in scripts}
        if missing:
            raise FileNotFoundError(f"Metro DDL files missing from {sql_dir}: {sorted(missing)}")
        scripts = [path for path in scripts if path.name in metro_scripts]
    elif args.trading_only:
        trading_scripts = {
            "00_create_schemas.sql", "01_shared_master_tables.sql",
            "02_silver_staging_control_tables.sql", "03_shared_master_country_type.sql",
            "05_shared_client_active_boolean.sql",
            "04_widen_silver_transformation_version.sql", "40_industrial_trading_tables.sql",
            "41_trading_transformations.sql",
            "57_shared_project_site_manager_columns.sql",
        }
        missing = trading_scripts - {path.name for path in scripts}
        if missing:
            raise FileNotFoundError(f"Trading DDL files missing from {sql_dir}: {sorted(missing)}")
        scripts = [path for path in scripts if path.name in trading_scripts]
    if not scripts:
        raise FileNotFoundError(f"No Silver DDL scripts found in {sql_dir}")

    connection = pymysql.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        with connection.cursor() as cursor:
            for script in scripts:
                sql = script.read_text(encoding="utf-8-sig")
                # Remove whole-line comments before splitting on semicolons;
                # comments themselves may contain semicolons.
                sql = re.sub(r"(?m)^\s*--[^\r\n]*", "", sql)
                statements = sql.split(";")
                for raw_statement in statements:
                    statement = raw_statement.strip()
                    if not statement:
                        continue
                    add_column = re.match(
                        r"ALTER\s+TABLE\s+`([^`]+)`\.`([^`]+)`\s+ADD\s+COLUMN\s+`([^`]+)`",
                        statement,
                        re.IGNORECASE,
                    )
                    if add_column:
                        database, table, column = add_column.groups()
                        cursor.execute(
                            "SELECT 1 FROM information_schema.columns "
                            "WHERE table_schema=%s AND table_name=%s AND column_name=%s",
                            (database, table, column),
                        )
                        if cursor.fetchone():
                            continue
                    drop_column = re.match(
                        r"ALTER\s+TABLE\s+`([^`]+)`\.`([^`]+)`\s+DROP\s+COLUMN\s+`([^`]+)`",
                        statement,
                        re.IGNORECASE,
                    )
                    if drop_column:
                        database, table, column = drop_column.groups()
                        cursor.execute(
                            "SELECT 1 FROM information_schema.columns "
                            "WHERE table_schema=%s AND table_name=%s AND column_name=%s",
                            (database, table, column),
                        )
                        if not cursor.fetchone():
                            continue
                    cursor.execute(statement)
                print(f"Applied {script.name}")

            expected = {
                "silver": {
                    "client_master_silver",
                    "project_site_master_silver",
                },
                "silver_stagging": {
                    "etl_silver_batch_log",
                    "etl_silver_entity_log",
                    "etl_silver_reject_log",
                    "etl_silver_error_log",
                    "etl_silver_load_state",
                },
            }
            if args.trading_only:
                expected["silver"].update({
                    "trading_category_master_silver", "trading_warehouse_master_silver",
                    "trading_supplier_master_silver", "trading_product_master_silver",
                    "trading_inventory_by_warehouse_silver", "trading_purchase_order_header_silver",
                    "trading_purchase_order_lines_silver", "trading_sales_order_header_silver",
                    "trading_sales_order_lines_silver", "trading_sales_invoice_silver",
                    "trading_delivery_note_silver",
                })
            for database, required_tables in expected.items():
                cursor.execute(
                    "SELECT table_name FROM information_schema.tables WHERE table_schema=%s",
                    (database,),
                )
                found = {row[0] for row in cursor.fetchall()}
                missing = required_tables - found
                if missing:
                    raise RuntimeError(f"DDL verification failed for {database}; missing {sorted(missing)}")
        print("Silver schemas and shared/control tables are ready.")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
