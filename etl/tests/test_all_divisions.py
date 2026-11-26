"""Source inventory and schema checks for all operational Bronze divisions."""
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import MagicMock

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

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from raqwani_etl.cli import load_dictionary  # noqa: E402
from raqwani_etl.divisions import get_division  # noqa: E402
from raqwani_etl.extraction.csv_reader import read_header  # noqa: E402

DATA_ROOT = Path(__file__).resolve().parents[2] / "Raqwani data"
DIVISIONS = {
    "Raqwani_Metro_Construction_Division": "metro_construction",
    "Raqwani_Ecotech_Shutdown_Division": "ecotech",
    "Raqwani_Heavy_Equipment_Rental_Masters": "heavy_equipment_rental",
    "Raqwani_Healthcare_Medical_Supplies_Division": "healthcare_medical_supplies",
    "Raqwani_Trading_Division": "trading",
    "Raqwani_Piping_and_Fabrication_Division": "piping_fabrication",
}


class TestAllDivisionSources(unittest.TestCase):
    def test_operational_sources_are_fully_configured_and_headers_match(self):
        for folder_name, key in DIVISIONS.items():
            with self.subTest(division=key):
                folder = DATA_ROOT / folder_name
                division = get_division(key)
                dictionary = load_dictionary(folder / division.dictionary_filename, division)
                self.assertEqual(
                    set(division.source_files),
                    {path.name for path in folder.glob("*.csv")
                     if "dictionary" not in path.name and "metadata" not in path.name
                     and "er_diagram" not in path.name and "er_diagrams" not in path.name
                     and path.name in division.source_files},
                )
                for filename in division.source_files:
                    expected = [column["column_name"] for column in dictionary[filename]]
                    self.assertEqual(read_header(folder / filename), expected, filename)

    def test_enterprise_dictionary_is_not_an_etl_division(self):
        with self.assertRaises(ValueError):
            get_division("enterprise_data_dictionary")


if __name__ == "__main__":
    unittest.main()
