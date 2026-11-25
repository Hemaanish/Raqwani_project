"""Create the configured Bronze database and audit tables."""
import pymysql

from raqwani_etl.auditing.load_state import ensure_audit_tables, move_existing_audit_tables
from raqwani_etl.config.settings import Settings


def main() -> None:
    settings = Settings.load()
    connection = pymysql.connect(
        host=settings.db_host, port=settings.db_port, user=settings.db_user,
        password=settings.db_password, charset="utf8mb4", autocommit=True,
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{settings.db_name}` CHARACTER SET utf8mb4")
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{settings.audit_db_name}` CHARACTER SET utf8mb4")
        moved = move_existing_audit_tables(connection, settings.db_name, settings.audit_db_name)
        connection.select_db(settings.db_name)
        ensure_audit_tables(connection, settings.audit_db_name)
        print(f"Initialized Bronze database {settings.db_name!r} and ETL audit database {settings.audit_db_name!r}")
        if moved:
            print(f"Moved existing audit tables: {', '.join(moved)}")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
