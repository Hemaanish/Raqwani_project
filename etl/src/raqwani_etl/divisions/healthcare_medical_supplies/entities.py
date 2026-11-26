"""Configured Healthcare and Medical Supplies CSV to Bronze table mapping."""
from raqwani_etl.divisions import DivisionConfig, METADATA_COLUMNS

SOURCE_FILES = (
    "client_master.csv",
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
    "project_site_master.csv",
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

_CLIENT_COLUMNS = (
    "client_id", "client_name", "arabic_name", "client_category", "cr_number",
    "vat_registration_number", "aramco_vendor_id", "headquarters_city", "country",
    "payment_terms", "credit_limit_sar", "is_active",
)
_SITE_COLUMNS = (
    "project_site_id", "project_name", "client_id", "epc_contractor_id", "site_type",
    "region", "nearest_city", "gps_coordinates", "operating_yard_id",
    "project_lead_manager", "status",
)


def _schema(filename: str, names: tuple[str, ...]) -> tuple[dict[str, str], ...]:
    return tuple({
        "table_name": filename,
        "column_name": name,
        "data_type": "VARCHAR(1024)",
        "is_nullable": "YES",
    } for name in names)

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
    supplemental_entities={
        "client_master.csv": _schema("client_master.csv", _CLIENT_COLUMNS),
        "project_site_master.csv": _schema("project_site_master.csv", _SITE_COLUMNS),
        "medical_ambulance_clinic_fleet.csv": tuple({
            "table_name": "medical_ambulance_clinic_fleet.csv",
            "column_name": name,
            "data_type": "VARCHAR(1024)",
            "is_nullable": "YES",
        } for name in (
            "unit_id", "service_code", "unit_type", "make_model_or_size", "plate_or_serial_no",
            "year_commissioned", "compliance_rating", "onboard_key_equipment", "assigned_depot_id",
            "assigned_depot_name", "rental_status", "daily_rate_sar", "monthly_rate_sar",
        )),
    },
)

__all__ = [
    "DIVISION_CONFIG",
    "DIVISION_NAME",
    "METADATA_COLUMNS",
    "SOURCE_FILES",
    "SOURCE_SYSTEM",
    "SUPPLEMENTAL_COLUMNS",
]
