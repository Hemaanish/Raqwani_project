"""Configured Ecotech Shutdown & Industrial Services CSV to Bronze table mapping."""
from raqwani_etl.divisions import DivisionConfig, METADATA_COLUMNS

SOURCE_FILES = (
    "client_master.csv",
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
    "project_site_master.csv",
)

DIVISION_NAME = "Ecotech Shutdown and Industrial Services"
SOURCE_SYSTEM = "Raqwani"

# Columns present in the operational CSVs and ER diagram but omitted from the CSV data dictionary.
SUPPLEMENTAL_COLUMNS: dict[str, tuple[dict[str, str], ...]] = {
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
    "client_master.csv": tuple({
        "table_name": "client_master.csv", "column_name": name,
        "data_type": "VARCHAR(1024)", "is_nullable": "YES",
    } for name in (
        "client_id", "client_name", "arabic_name", "client_category", "cr_number",
        "vat_registration_number", "aramco_vendor_id", "headquarters_city", "country",
        "payment_terms", "credit_limit_sar", "is_active",
    )),
    "project_site_master.csv": tuple({
        "table_name": "project_site_master.csv", "column_name": name,
        "data_type": "VARCHAR(1024)", "is_nullable": "YES",
    } for name in (
        "project_site_id", "project_name", "client_id", "epc_contractor_id", "site_type",
        "region", "nearest_city", "gps_coordinates", "operating_yard_id",
        "project_lead_manager", "status",
    )),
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
    supplemental_columns={
        **SUPPLEMENTAL_COLUMNS,
        "ecotech_lab_test_and_inspection_log.csv": (
            {"table_name": "ecotech_lab_test_and_inspection_log.csv",
             "column_name": "standard_code", "data_type": "VARCHAR(255)",
             "is_nullable": "YES"},
        ),
    },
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
