"""Tests for Ecotech Shutdown & Industrial Services Bronze ETL."""
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import MagicMock, patch

# Allow running tests with stdlib unittest even if third-party runtime deps aren't installed yet.
if "dotenv" not in sys.modules:
    dotenv_stub = types.ModuleType("dotenv")
    dotenv_stub.load_dotenv = lambda *args, **kwargs: False
    sys.modules["dotenv"] = dotenv_stub

if "pymysql" not in sys.modules:
    pymysql_stub = types.ModuleType("pymysql")
    pymysql_stub.connect = MagicMock()
    cursors_stub = types.ModuleType("pymysql.cursors")
    cursors_stub.DictCursor = object
    sys.modules["pymysql"] = pymysql_stub
    sys.modules["pymysql.cursors"] = cursors_stub

from raqwani_etl.cli import archive_file, load_dictionary  # noqa: E402
from raqwani_etl.config.settings import Settings  # noqa: E402
from raqwani_etl.divisions import get_division  # noqa: E402
from raqwani_etl.divisions.ecotech.entities import DIVISION_NAME, SOURCE_FILES, SOURCE_SYSTEM  # noqa: E402
from raqwani_etl.extraction.csv_reader import read_header  # noqa: E402
from raqwani_etl.extraction.source_discovery import discover_sources  # noqa: E402
from raqwani_etl.loading.bronze_loader import ensure_bronze_table, insert_batch, mysql_type  # noqa: E402


ECOTECH_DATA_DIR = Path(__file__).resolve().parents[2] / "Raqwani data" / "Raqwani_Ecotech_Shutdown_Division"


class TestEcotechDivisionConfig(unittest.TestCase):
    def test_division_registry_resolves_ecotech_and_metro(self):
        ecotech = get_division("ecotech")
        metro = get_division("metro_construction")
        self.assertEqual(ecotech.division_name, "Ecotech Shutdown and Industrial Services")
        self.assertEqual(len(ecotech.source_files), 11)
        self.assertEqual(metro.division_name, "Metro Construction and Maintenance")
        self.assertEqual(len(metro.source_files), 10)

    def test_settings_load_ecotech_defaults_even_with_metro_env(self):
        env = {
            "SOURCE_ROOT": "../Raqwani data/Raqwani_Metro_Construction_Division",
            "PROCESSED_ROOT": "processed_data/Raqwani_Metro_Construction_Division",
        }
        with patch.dict(os.environ, env, clear=True):
            settings = Settings.load(division="ecotech")
        self.assertEqual(settings.division.key, "ecotech")
        self.assertEqual(settings.source_root.name, "Raqwani_Ecotech_Shutdown_Division")
        self.assertEqual(settings.processed_root.name, "Raqwani_Ecotech_Shutdown_Division")


class TestEcotechSchemaAndDiscovery(unittest.TestCase):
    def test_archive_file_always_adds_a_utc_timestamp(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "client_master.csv"
            processed = root / "processed"
            source.write_text("client_id\nC-001\n", encoding="utf-8")

            archived = archive_file(source, processed)

            self.assertFalse(source.exists())
            self.assertTrue(archived.is_file())
            self.assertRegex(
                archived.name,
                r"^client_master__\d{8}T\d{6}\.\d{6}Z\.csv$",
            )

    def test_discover_sources_finds_all_11_ecotech_csvs(self):
        if not ECOTECH_DATA_DIR.is_dir():
            self.skipTest("Ecotech data directory not present")
        discovered = discover_sources(ECOTECH_DATA_DIR, SOURCE_FILES)
        self.assertEqual([p.name for p in discovered], list(SOURCE_FILES))

    def test_every_ecotech_csv_header_matches_resolved_dictionary(self):
        if not ECOTECH_DATA_DIR.is_dir():
            self.skipTest("Ecotech data directory not present")
        division = get_division("ecotech")
        dictionary = load_dictionary(ECOTECH_DATA_DIR / division.dictionary_filename, division)
        for filename in SOURCE_FILES:
            csv_path = ECOTECH_DATA_DIR / filename
            header = read_header(csv_path)
            expected = [col["column_name"] for col in dictionary[filename]]
            self.assertEqual(header, expected, f"Header mismatch in {filename}")

    def test_mysql_type_preserves_varchar_and_widens_typed_columns(self):
        self.assertEqual(mysql_type("VARCHAR(50)"), "TEXT")
        self.assertEqual(mysql_type("VARCHAR(255)"), "TEXT")
        self.assertEqual(mysql_type("TEXT"), "TEXT")
        self.assertEqual(mysql_type("DECIMAL(18,2)"), "VARCHAR(1024)")
        self.assertEqual(mysql_type("DECIMAL(5,2)"), "VARCHAR(1024)")
        self.assertEqual(mysql_type("INT"), "VARCHAR(1024)")
        self.assertEqual(mysql_type("DATE"), "VARCHAR(1024)")

    def test_ensure_bronze_table_widens_existing_varchar_for_source_text(self):
        columns = [{
            "column_name": "scope_description",
            "data_type": "VARCHAR(255)",
            "is_nullable": "NO",
        }]
        cursor = MagicMock()
        cursor.fetchone.return_value = None
        cursor.fetchall.return_value = [
            {"Field": "scope_description", "Type": "varchar(255)"},
        ]
        connection = MagicMock()
        connection.cursor.return_value.__enter__.return_value = cursor

        ensure_bronze_table(connection, "medical_contract_header_bronze", columns)

        alter_statements = [call.args[0] for call in cursor.execute.call_args_list]
        self.assertTrue(any(
            "MODIFY COLUMN `scope_description` TEXT NOT NULL" in statement
            for statement in alter_statements
        ))

    def test_ensure_bronze_table_and_insert_batch_use_ecotech_lineage(self):
        columns = [
            {"column_name": "item_id", "data_type": "VARCHAR(255)", "is_nullable": "NO"},
            {"column_name": "unit_cost_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "NO"},
        ]
        cursor = MagicMock()
        cursor.fetchone.return_value = None
        cursor.fetchall.return_value = [
            {"Field": "item_id", "Type": "varchar(255)"},
            {"Field": "unit_cost_sar", "Type": "varchar(1024)"},
        ]
        connection = MagicMock()
        connection.cursor.return_value.__enter__.return_value = cursor

        ensure_bronze_table(connection, "ecotech_chemical_and_pigging_catalog_bronze", columns)
        create_sql = cursor.execute.call_args_list[0].args[0]
        self.assertIn("CREATE TABLE IF NOT EXISTS `ecotech_chemical_and_pigging_catalog_bronze`", create_sql)
        self.assertIn("`unit_cost_sar` VARCHAR(1024) NOT NULL", create_sql)

        insert_batch(
            cursor,
            "ecotech_chemical_and_pigging_catalog_bronze",
            columns,
            [["ECO-CHM-001", "3.80"]],
            "ecotech_chemical_and_pigging_catalog.csv",
            "load-123",
            division_name=DIVISION_NAME,
            source_system=SOURCE_SYSTEM,
        )
        insert_sql, values = cursor.executemany.call_args.args
        self.assertIn("`_division_name`", insert_sql)
        self.assertEqual(values[0][2:6], (
            "ecotech_chemical_and_pigging_catalog.csv",
            SOURCE_SYSTEM,
            DIVISION_NAME,
            "load-123",
        ))


if __name__ == "__main__":
    unittest.main()
