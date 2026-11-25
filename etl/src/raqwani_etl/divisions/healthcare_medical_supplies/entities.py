"""Configured Healthcare and Medical Supplies CSV to Bronze table mapping."""
from raqwani_etl.divisions import DivisionConfig, METADATA_COLUMNS

SOURCE_FILES = (
    "medical_ambulance_clinic_fleet.csv",
    "medical_batch_inventory.csv",
    "medical_biomedical_service_log.csv",
    "medical_category_master.csv",
    "medical_contract_header.csv",
    "medical_dispatch_delivery_note.csv",
    "medical_order_and_deployment_lines.csv",
    "medical_product_catalog.csv",
    "medical_sales_invoice.csv",
    "medical_service_catalog.csv",
)

DIVISION_NAME = "Healthcare and Medical Supplies"
SOURCE_SYSTEM = "Raqwani"

# Present in the operational CSV and ER diagram but omitted from the CSV data dictionary.
SUPPLEMENTAL_COLUMNS: dict[str, tuple[dict[str, str], ...]] = {
    "medical_ambulance_clinic_fleet.csv": (
        {
            "table_name": "medical_ambulance_clinic_fleet.csv",
            "column_name": "service_code",
            "data_type": "VARCHAR(50)",
            "is_nullable": "NO",
            "position": "1",
        },
    ),
}

DIVISION_CONFIG = DivisionConfig(
    key="healthcare_medical_supplies",
    short_label="Healthcare Medical Supplies",
    division_name=DIVISION_NAME,
    source_system=SOURCE_SYSTEM,
    pipeline_name="healthcare_medical_supplies_bronze_ingestion",
    log_filename="healthcare_medical_supplies_etl.log",
    dictionary_filename="healthcare_and_medical_supplies_data_dictionary.csv",
    default_source_root="../Raqwani data/Raqwani_Healthcare_Medical_Supplies_Division",
    default_processed_root="processed_data/Raqwani_Healthcare_Medical_Supplies_Division",
    source_files=SOURCE_FILES,
    env_prefix="HEALTHCARE_MEDICAL_SUPPLIES_",
    supplemental_columns=SUPPLEMENTAL_COLUMNS,
)

__all__ = [
    "DIVISION_CONFIG",
    "DIVISION_NAME",
    "METADATA_COLUMNS",
    "SOURCE_FILES",
    "SOURCE_SYSTEM",
    "SUPPLEMENTAL_COLUMNS",
]
