"""Configured Piping and Fabrication CSV to Bronze table mapping."""
from raqwani_etl.divisions import DivisionConfig

SOURCE_FILES = (
    "fabrication_category_master.csv",
    "fabrication_delivery_note.csv",
    "fabrication_facility_master.csv",
    "fabrication_job_order_header.csv",
    "fabrication_sales_invoice.csv",
    "pipe_spool_bom_component_lines.csv",
    "pipe_spool_tracking_lines.csv",
    "piping_metallurgy_master.csv",
    "piping_product_catalog.csv",
    "spool_qa_inspection_log.csv",
    "welding_procedure_wps_master.csv",
    "client_master.csv",
    "project_site_master.csv",
)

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
_BOM_COLUMNS = (
    "bom_line_id", "spool_id", "item_sku", "component_category", "component_quantity",
    "unit_cost_sar", "extended_cost_sar", "weld_joint_number", "installation_status",
)

def _schema(filename: str, names: tuple[str, ...]) -> tuple[dict[str, str], ...]:
    return tuple({
        "table_name": filename,
        "column_name": name,
        "data_type": "VARCHAR(1024)",
        "is_nullable": "YES",
    } for name in names)

DIVISION_CONFIG = DivisionConfig(
    key="piping_fabrication",
    short_label="Piping and Fabrication",
    division_name="Piping and Fabrication",
    source_system="Raqwani",
    pipeline_name="piping_fabrication_bronze_ingestion",
    log_filename="piping_fabrication_etl.log",
    dictionary_filename="piping_and_fabrication_data_dictionary.csv",
    default_source_root="../Raqwani data/Raqwani_Piping_and_Fabrication_Division",
    default_processed_root="processed_data/Raqwani_Piping_and_Fabrication_Division",
    source_files=SOURCE_FILES,
    env_prefix="PIPING_FABRICATION_",
    supplemental_columns={
        "piping_product_catalog.csv": ({
            "table_name": "piping_product_catalog.csv",
            "column_name": "dimension_id",
            "data_type": "VARCHAR(50)",
            "is_nullable": "YES",
            "position": "1",
        },),
        "spool_qa_inspection_log.csv": ({
            "table_name": "spool_qa_inspection_log.csv",
            "column_name": "inspection_id",
            "data_type": "VARCHAR(50)",
            "key_type": "PRIMARY KEY",
            "is_nullable": "NO",
            "position": "1",
        },),
    },
    supplemental_entities={
        "client_master.csv": _schema("client_master.csv", _CLIENT_COLUMNS),
        "project_site_master.csv": _schema("project_site_master.csv", _SITE_COLUMNS),
        "fabrication_category_master.csv": _schema("fabrication_category_master.csv", (
            "dimension_id", "dimension_name", "tagline", "description", "key_elements",
        )),
        "pipe_spool_bom_component_lines.csv": _schema(
            "pipe_spool_bom_component_lines.csv", _BOM_COLUMNS
        ),
    },
)
