"""Configured Industrial Trading CSV to Bronze table mapping."""
from raqwani_etl.divisions import DivisionConfig

SOURCE_FILES = (
    "trading_category_master.csv",
    "trading_delivery_note.csv",
    "trading_inventory_by_warehouse.csv",
    "trading_product_master.csv",
    "trading_purchase_order_header.csv",
    "trading_purchase_order_lines.csv",
    "trading_sales_invoice.csv",
    "trading_sales_order_header.csv",
    "trading_sales_order_lines.csv",
    "trading_supplier_master.csv",
    "trading_warehouse_master.csv",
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
def _schema(filename: str, names: tuple[str, ...]) -> tuple[dict[str, str], ...]:
    return tuple({
        "table_name": filename,
        "column_name": name,
        "data_type": "VARCHAR(1024)",
        "is_nullable": "YES",
    } for name in names)

DIVISION_CONFIG = DivisionConfig(
    key="trading",
    short_label="Trading",
    division_name="Industrial Trading",
    source_system="Raqwani",
    pipeline_name="industrial_trading_bronze_ingestion",
    log_filename="industrial_trading_etl.log",
    dictionary_filename="industrial_trading_data_dictionary.csv",
    default_source_root="../Raqwani data/Raqwani_Trading_Division",
    default_processed_root="processed_data/Raqwani_Trading_Division",
    source_files=SOURCE_FILES,
    env_prefix="TRADING_",
    supplemental_entities={
        "client_master.csv": _schema("client_master.csv", _CLIENT_COLUMNS),
        "project_site_master.csv": _schema("project_site_master.csv", _SITE_COLUMNS),
        "trading_warehouse_master.csv": tuple({
            "table_name": "trading_warehouse_master.csv",
            "column_name": name,
            "data_type": "VARCHAR(1024)",
            "is_nullable": "YES",
        } for name in (
            "warehouse_id", "warehouse_name", "city", "region", "location_address",
            "storage_capacity_sqft", "warehouse_manager", "contact_phone",
        )),
    },
)
