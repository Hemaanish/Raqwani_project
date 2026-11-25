"""Configured Heavy Equipment Rental CSV to Bronze table mapping."""
from raqwani_etl.divisions import DivisionConfig, METADATA_COLUMNS

SOURCE_FILES = (
    "client_master.csv",
    "client_master_no_arabic.csv",
    "daily_equipment_timesheet.csv",
    "equipment_category_master.csv",
    "equipment_fleet_master.csv",
    "equipment_maintenance_log.csv",
    "equipment_operator_master.csv",
    "equipment_type_master.csv",
    "project_site_master.csv",
    "rental_billing_invoice.csv",
    "rental_contract_header.csv",
    "rental_contract_lines.csv",
    "yard_location_master.csv",
)

DIVISION_NAME = "Heavy Equipment Rental"
SOURCE_SYSTEM = "Raqwani"

DIVISION_CONFIG = DivisionConfig(
    key="heavy_equipment_rental",
    short_label="Heavy Equipment Rental",
    division_name=DIVISION_NAME,
    source_system=SOURCE_SYSTEM,
    pipeline_name="heavy_equipment_rental_bronze_ingestion",
    log_filename="heavy_equipment_rental_etl.log",
    dictionary_filename="heavy_equipment_rental_data_dictionary.csv",
    default_source_root="../Raqwani data/Raqwani_Heavy_Equipment_Rental_Masters",
    default_processed_root="processed_data/Raqwani_Heavy_Equipment_Rental_Masters",
    source_files=SOURCE_FILES,
    env_prefix="HEAVY_EQUIPMENT_RENTAL_",
)

__all__ = [
    "DIVISION_CONFIG",
    "DIVISION_NAME",
    "METADATA_COLUMNS",
    "SOURCE_FILES",
    "SOURCE_SYSTEM",
]
