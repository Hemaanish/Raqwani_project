"""Tests for Ecotech Shutdown & Industrial Services Bronze ETL."""
import os
from datetime import date
from pathlib import Path
import sys
import tempfile
import types
import unittest
from decimal import Decimal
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
from raqwani_etl.silver import ecotech_shutdown_transformation as silver_transformation  # noqa: E402


ECOTECH_DATA_DIR = Path(__file__).resolve().parents[2] / "Raqwani data" / "Raqwani_Ecotech_Shutdown_Division"
ECOTECH_ARCHIVE_DIR = Path(__file__).resolve().parents[1] / "processed_data" / "Raqwani_Ecotech_Shutdown_Division"


def _ecotech_csv(filename):
    raw = ECOTECH_DATA_DIR / filename
    if raw.is_file():
        return raw
    archived = sorted(ECOTECH_ARCHIVE_DIR.glob(f"{Path(filename).stem}__*.csv"))
    return archived[-1] if archived else None


def _ecotech_source_data_available():
    return all(_ecotech_csv(filename) is not None for filename in SOURCE_FILES)


class TestEcotechDivisionConfig(unittest.TestCase):
    def test_division_registry_resolves_ecotech(self):
        ecotech = get_division("ecotech")
        self.assertEqual(ecotech.division_name, "Ecotech Shutdown and Industrial Services")
        self.assertEqual(len(ecotech.source_files), 13)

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

    def test_all_13_ecotech_csvs_are_available_raw_or_archived(self):
        if not _ecotech_source_data_available():
            self.skipTest("Ecotech CSV inputs are not included in this checkout")
        available = [_ecotech_csv(filename) for filename in SOURCE_FILES]
        self.assertTrue(all(path is not None for path in available), "one or more Ecotech CSVs are missing")
        self.assertEqual(len(available), 13)

    def test_every_ecotech_csv_header_matches_resolved_dictionary(self):
        if not _ecotech_source_data_available():
            self.skipTest("Ecotech CSV inputs are not included in this checkout")
        division = get_division("ecotech")
        dictionary = load_dictionary(ECOTECH_DATA_DIR / division.dictionary_filename, division)
        for filename in SOURCE_FILES:
            csv_path = _ecotech_csv(filename)
            self.assertIsNotNone(csv_path, f"missing raw or archived CSV for {filename}")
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


class TestEcotechSilverTransformations(unittest.TestCase):
    def test_all_documented_uom_mappings_and_catalog_derivations(self):
        mappings = {
            "Box/100": ("BOX", Decimal("100"), "EA"),
            "Can (1 KG)": ("CAN", Decimal("1"), "KG"),
            "Cylinder (50L)": ("CYL", Decimal("50"), "L"),
            "KG": ("KG", Decimal("1"), "KG"),
            "Liter": ("L", Decimal("1"), "L"),
            "Metric Ton": ("MT", Decimal("1"), "MT"),
            "Cubic Meter": ("M3", Decimal("1"), "M3"),
            "Piece": ("EA", Decimal("1"), "EA"),
            "Unit": ("EA", Decimal("1"), "EA"),
            "Set": ("SET", Decimal("1"), "SET"),
        }
        for source_uom, expected in mappings.items():
            with self.subTest(source_uom=source_uom):
                values = {
                    "unit_of_measure": source_uom,
                    "unit_cost_sar": Decimal("2.00"),
                    "unit_price_sar": Decimal("5.00"),
                    "quantity_available": Decimal("3.00"),
                    "reorder_level_qty": Decimal("3.00"),
                    "un_hazmat_code": "UN 1789 Class 8",
                }
                derived = silver_transformation.derive_values(
                    values, "ecotech_chemical_and_pigging_catalog.csv"
                )
                self.assertEqual(
                    (derived["uom_code"], derived["pack_conversion_qty"], derived["base_unit_code"]),
                    expected,
                )
                self.assertEqual(derived["gross_unit_margin_sar"], Decimal("3.00"))
                self.assertEqual(derived["needs_reorder"], 1)
                self.assertEqual(derived["is_hazmat_controlled"], 1)

    def test_fleet_job_lab_invoice_and_work_order_derivations(self):
        self.assertEqual(
            silver_transformation.derive_values(
                {"power_rating_and_atex": "Zone-2 motor"},
                "ecotech_specialized_fleet_master.csv",
            )["is_atex_zone_certified"],
            1,
        )
        self.assertEqual(
            silver_transformation.derive_values(
                {"reynolds_number_achieved": 4000},
                "ecotech_service_execution_job_lines.csv",
            )["is_turbulent_flow_achieved"],
            1,
        )
        self.assertEqual(
            silver_transformation.derive_values(
                {"test_verdict": "Passed & Approved"},
                "ecotech_lab_test_and_inspection_log.csv",
            )["is_lab_test_passed"],
            1,
        )
        invoice = silver_transformation.derive_values(
            {
                "subtotal_amount_sar": Decimal("100.00"),
                "vat_15_percent_sar": Decimal("15.00"),
                "payment_status": "Paid",
            },
            "ecotech_sales_invoice.csv",
        )
        self.assertEqual(invoice["expected_vat_15_sar"], Decimal("15.00"))
        self.assertEqual(invoice["vat_variance_sar"], Decimal("0.00"))
        self.assertEqual(invoice["is_paid"], 1)
        work_order = silver_transformation.derive_values(
            {
                "plant_unit_area": "Unit-10 / Loop 383",
                "start_date": date(2026, 1, 1),
                "end_date": date(2026, 1, 4),
            },
            "ecotech_work_order_header.csv",
        )
        self.assertEqual(work_order, {
            "plant_unit_code": "UNIT-10",
            "loop_tag_ref": "LOOP-383",
            "work_order_duration_days": 3,
        })

    def test_invoice_total_reconciliation_is_a_rejection(self):
        findings = silver_transformation.validate_row(
            {
                "invoice_number": "INV-1",
                "zatca_qr_uuid": "ZATCA-ECO-12345678-0001",
                "subtotal_amount_sar": Decimal("100.00"),
                "vat_15_percent_sar": Decimal("15.00"),
                "total_invoice_amount_sar": Decimal("116.00"),
            },
            "ecotech_sales_invoice.csv",
        )
        self.assertTrue(any(
            rule == "ECOTECH_INVOICE_TOTAL_RECON" and severity == "ERROR"
            for rule, severity, _ in findings
        ))

    def test_acid_neutralization_is_limited_to_chemical_cleaning_discipline(self):
        unneutralized = silver_transformation._unneutralized_acid_jobs(
            [
                {"job_line_id": "JOB-CHM", "chemical_name": "Hydrochloric Acid", "injection_stage": "Degreasing & Circulation"},
                {"job_line_id": "JOB-OIL", "chemical_name": "Acid Cleaner", "injection_stage": "Degreasing & Circulation"},
            ],
            [
                {"job_line_id": "JOB-CHM", "work_order_id": "WO-CHM"},
                {"job_line_id": "JOB-OIL", "work_order_id": "WO-OIL"},
            ],
            {
                "WO-CHM": {"primary_discipline_code": "DISC-CHM-CLN"},
                "WO-OIL": {"primary_discipline_code": "DISC-OIL-HVOF"},
            },
        )
        self.assertEqual(unneutralized, {"JOB-CHM"})


if __name__ == "__main__":
    unittest.main()
