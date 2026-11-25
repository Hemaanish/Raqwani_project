"""Configured Ecotech Shutdown & Industrial Services CSV to Bronze table mapping."""
from raqwani_etl.divisions import DivisionConfig, METADATA_COLUMNS

SOURCE_FILES = (
    "ecotech_chemical_and_pigging_catalog.csv",
    "ecotech_cleanliness_standard_master.csv",
    "ecotech_equipment_mobilization_note.csv",
    "ecotech_job_chemical_consumption_lines.csv",
    "ecotech_lab_test_and_inspection_log.csv",
    "ecotech_sales_invoice.csv",
    "ecotech_service_discipline_master.csv",
    "ecotech_service_execution_job_lines.csv",
    "ecotech_specialized_fleet_master.csv",
    "ecotech_turnaround_project_master.csv",
    "ecotech_work_order_header.csv",
)

DIVISION_NAME = "Ecotech Shutdown and Industrial Services"
SOURCE_SYSTEM = "Raqwani"

# Columns present in the operational CSVs and ER diagram but omitted from the CSV data dictionary.
SUPPLEMENTAL_COLUMNS: dict[str, tuple[dict[str, str], ...]] = {
    "ecotech_lab_test_and_inspection_log.csv": (
        {
            "table_name": "ecotech_lab_test_and_inspection_log.csv",
            "column_name": "standard_code",
            "data_type": "VARCHAR(255)",
            "is_nullable": "YES",
        },
    ),
    "ecotech_service_execution_job_lines.csv": (
        {
            "table_name": "ecotech_service_execution_job_lines.csv",
            "column_name": "target_cleanliness_standard_code",
            "data_type": "VARCHAR(255)",
            "is_nullable": "YES",
        },
    ),
}

# Operational table present in the Ecotech folder and ER diagram but omitted from the CSV dictionary.
SUPPLEMENTAL_ENTITIES: dict[str, tuple[dict[str, str], ...]] = {
    "ecotech_job_chemical_consumption_lines.csv": (
        {"table_name": "ecotech_job_chemical_consumption_lines.csv", "column_name": "consumption_line_id", "data_type": "VARCHAR(255)", "is_nullable": "NO"},
        {"table_name": "ecotech_job_chemical_consumption_lines.csv", "column_name": "job_line_id", "data_type": "VARCHAR(255)", "is_nullable": "NO"},
        {"table_name": "ecotech_job_chemical_consumption_lines.csv", "column_name": "item_id", "data_type": "VARCHAR(255)", "is_nullable": "NO"},
        {"table_name": "ecotech_job_chemical_consumption_lines.csv", "column_name": "chemical_name", "data_type": "VARCHAR(255)", "is_nullable": "NO"},
        {"table_name": "ecotech_job_chemical_consumption_lines.csv", "column_name": "dosage_quantity_liters_or_kg", "data_type": "DECIMAL(14,2)", "is_nullable": "NO"},
        {"table_name": "ecotech_job_chemical_consumption_lines.csv", "column_name": "unit_cost_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "NO"},
        {"table_name": "ecotech_job_chemical_consumption_lines.csv", "column_name": "total_chemical_cost_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "NO"},
        {"table_name": "ecotech_job_chemical_consumption_lines.csv", "column_name": "injection_stage", "data_type": "VARCHAR(255)", "is_nullable": "NO"},
    ),
}

DIVISION_CONFIG = DivisionConfig(
    key="ecotech",
    short_label="Ecotech",
    division_name=DIVISION_NAME,
    source_system=SOURCE_SYSTEM,
    pipeline_name="ecotech_bronze_ingestion",
    log_filename="ecotech_etl.log",
    dictionary_filename="ecotech_shutdown_and_industrial_services_data_dictionary.csv",
    default_source_root="../Raqwani data/Raqwani_Ecotech_Shutdown_Division",
    default_processed_root="processed_data/Raqwani_Ecotech_Shutdown_Division",
    source_files=SOURCE_FILES,
    env_prefix="ECOTECH_",
    supplemental_columns=SUPPLEMENTAL_COLUMNS,
    supplemental_entities=SUPPLEMENTAL_ENTITIES,
)

__all__ = [
    "DIVISION_CONFIG",
    "DIVISION_NAME",
    "METADATA_COLUMNS",
    "SOURCE_FILES",
    "SOURCE_SYSTEM",
    "SUPPLEMENTAL_COLUMNS",
    "SUPPLEMENTAL_ENTITIES",
]
