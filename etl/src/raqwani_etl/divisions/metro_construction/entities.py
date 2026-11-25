"""Configured Metro CSV to Bronze table mapping."""

SOURCE_FILES = (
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
)

DIVISION_NAME = "Metro Construction and Maintenance"
SOURCE_SYSTEM = "Raqwani"
METADATA_COLUMNS = (
    "_source_file_name", "_source_system", "_division_name", "_load_id", "_ingested_at"
)
