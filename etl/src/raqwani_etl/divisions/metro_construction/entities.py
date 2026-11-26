"""Configured Metro CSV to Bronze table mapping."""
from raqwani_etl.divisions import DivisionConfig, METADATA_COLUMNS

SOURCE_FILES = (
    "client_master.csv",
    "metro_boq_bill_of_quantities_master.csv",
    "metro_construction_material_catalog.csv",
    "metro_construction_project_master.csv",
    "metro_interim_payment_certificate_invoice.csv",
    "metro_material_site_delivery_note.csv",
    "metro_prime_contract_header.csv",
    "metro_progress_measurement_lines.csv",
    "metro_site_inspection_request_qa_log.csv",
    "metro_skilled_manpower_master.csv",
    "metro_trade_discipline_master.csv",
    "project_site_master.csv",
)

DIVISION_NAME = "Metro Construction and Maintenance"
SOURCE_SYSTEM = "Raqwani"

_SHARED_COLUMNS = {
    "client_master.csv": (
        "client_id", "client_name", "arabic_name", "client_category", "cr_number",
        "vat_registration_number", "aramco_vendor_id", "headquarters_city", "country",
        "payment_terms", "credit_limit_sar", "is_active",
    ),
    "project_site_master.csv": (
        "project_site_id", "project_name", "client_id", "epc_contractor_id", "site_type",
        "region", "nearest_city", "gps_coordinates", "operating_yard_id",
        "project_lead_manager", "status",
    ),
}


def _shared_schema(filename: str, names: tuple[str, ...]) -> tuple[dict[str, str], ...]:
    return tuple({
        "table_name": filename, "column_name": name,
        "data_type": "VARCHAR(1024)", "is_nullable": "YES",
    } for name in names)

DIVISION_CONFIG = DivisionConfig(
    key="metro_construction",
    short_label="Metro",
    division_name=DIVISION_NAME,
    source_system=SOURCE_SYSTEM,
    pipeline_name="metro_construction_bronze_ingestion",
    log_filename="metro_construction_etl.log",
    dictionary_filename="metro_construction_and_maintenance_data_dictionary.csv",
    default_source_root="../Raqwani data/Raqwani_Metro_Construction_Division",
    default_processed_root="processed_data/Raqwani_Metro_Construction_Division",
    source_files=SOURCE_FILES,
    supplemental_entities={
        filename: _shared_schema(filename, names)
        for filename, names in _SHARED_COLUMNS.items()
    },
)

__all__ = [
    "DIVISION_CONFIG",
    "DIVISION_NAME",
    "METADATA_COLUMNS",
    "SOURCE_FILES",
    "SOURCE_SYSTEM",
]
