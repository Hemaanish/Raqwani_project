"""Metro Silver entity ordering, keys, and technical columns."""

import csv
from pathlib import Path

from raqwani_etl.divisions.metro_construction.entities import DIVISION_CONFIG

DIVISION = "Metro Construction and Maintenance"
CHUNK_SIZE_DEFAULT = 5000
TRANSFORMATION_VERSION = "metro-v6-manager-split"
TECHNICAL_COLUMNS = {
    "ingested_at": "DATETIME(6) NOT NULL",
    "updated_at": "DATETIME(6) NOT NULL",
    "source_table": "VARCHAR(128) NOT NULL",
    "row_hash": "CHAR(64) NOT NULL",
}
METRO_LINEAGE_COLUMNS = {
    "source_file_name": "VARCHAR(255) NULL",
    "source_system": "VARCHAR(100) NULL",
    "division_name": "VARCHAR(100) NULL",
    "source_load_id": "VARCHAR(64) NULL",
    "source_ingested_at": "DATETIME(6) NULL",
}
DERIVED_SCHEMAS = {
    "client_master.csv": (("payment_terms_days", "INT"),),
    "project_site_master.csv": (("latitude", "DECIMAL(10,6)"), ("longitude", "DECIMAL(10,6)"),
                                ),
    "metro_boq_bill_of_quantities_master.csv": (("uom_code", "VARCHAR(20)"),
        ("pack_size", "VARCHAR(100)"), ("pack_conversion_qty", "DECIMAL(14,2)"),
        ("base_unit_code", "VARCHAR(20)")),
    "metro_construction_material_catalog.csv": (("uom_code", "VARCHAR(20)"),
        ("pack_size", "VARCHAR(100)"), ("pack_conversion_qty", "DECIMAL(14,2)"),
        ("base_unit_code", "VARCHAR(20)"), ("gross_unit_margin_sar", "DECIMAL(18,2)"),
        ("needs_reorder", "BOOLEAN")),
    "metro_skilled_manpower_master.csv": (("designation", "VARCHAR(100)"),
        ("annual_payroll_sar", "DECIMAL(18,2)")),
    "metro_prime_contract_header.csv": (("contract_duration_days", "INT"),
        ("expected_performance_bond_10pct", "DECIMAL(18,2)")),
    "metro_progress_measurement_lines.csv": (("remaining_boq_quantity", "DECIMAL(14,2)"),
        ("is_over_boq_ceiling", "BOOLEAN")),
    "metro_material_site_delivery_note.csv": (("uom_code", "VARCHAR(20)"),
        ("pack_size", "VARCHAR(100)"), ("pack_conversion_qty", "DECIMAL(14,2)"),
        ("base_unit_code", "VARCHAR(20)"), ("is_mill_cert_verified", "BOOLEAN")),
    "metro_site_inspection_request_qa_log.csv": (("lead_consultant_designation", "VARCHAR(100)"),
        ("lead_consultant_clean_name", "VARCHAR(255)"), ("is_wir_approved", "BOOLEAN")),
    "metro_interim_payment_certificate_invoice.csv": (("expected_retention_sar", "DECIMAL(18,2)"),
        ("expected_vat_15_sar", "DECIMAL(18,2)"), ("vat_variance_sar", "DECIMAL(18,2)"),
        ("is_paid", "BOOLEAN")),
}
DERIVED_COLUMNS = frozenset(
    name for schema in DERIVED_SCHEMAS.values() for name, _ in schema
 ) | frozenset({"project_lead_manager_designation", "project_lead_manager_name"})
SOURCE_ONLY_COLUMNS = {"project_site_master.csv": frozenset({"project_lead_manager"})}
LATEST_WINS_FILES = frozenset({
    "metro_progress_measurement_lines.csv",
    "metro_material_site_delivery_note.csv",
})
SUPPLEMENTAL_COLUMNS = {
    filename: tuple({"table_name": filename, "column_name": name, "data_type": data_type,
                     "key_type": "ATTRIBUTE", "is_nullable": "YES"}
                    for name, data_type in schema)
    for filename, schema in DERIVED_SCHEMAS.items()
}
SILVER_TYPE_OVERRIDES = {
    "metro_construction_material_catalog.csv": {
        "quantity_on_hand": "DECIMAL(14,2)",
        "quantity_allocated": "DECIMAL(14,2)",
        "quantity_available": "DECIMAL(14,2)",
        "quantity_consumed_ytd": "DECIMAL(14,2)",
        "reorder_level_qty": "DECIMAL(14,2)",
    },
}
METRO_KEY_OVERRIDES = {
    "client_master.csv": ("client_id",),
    "project_site_master.csv": ("project_site_id",),
    "metro_construction_project_master.csv": ("project_id",),
    "metro_prime_contract_header.csv": ("contract_id",),
    "metro_interim_payment_certificate_invoice.csv": ("ipc_invoice_id",),
}
LOAD_ORDER = (
    "client_master.csv", "project_site_master.csv", "metro_trade_discipline_master.csv",
    "metro_boq_bill_of_quantities_master.csv", "metro_construction_material_catalog.csv",
    "metro_skilled_manpower_master.csv", "metro_construction_project_master.csv",
    "metro_prime_contract_header.csv", "metro_progress_measurement_lines.csv",
    "metro_material_site_delivery_note.csv", "metro_site_inspection_request_qa_log.csv",
    "metro_interim_payment_certificate_invoice.csv",
)


def load_dictionary(path: Path) -> dict[str, list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        grouped: dict[str, list[dict[str, str]]] = {}
        for row in csv.DictReader(stream):
            grouped.setdefault(row["table_name"], []).append(row)
    return grouped


def load_entity_dictionary(path: Path) -> dict[str, list[dict[str, str]]]:
    """Load dictionary definitions and include Metro supplemental schemas."""
    dictionary = load_dictionary(path)
    for filename, columns in SUPPLEMENTAL_COLUMNS.items():
        dictionary.setdefault(filename, []).extend(dict(column) for column in columns)
    for filename, columns in DIVISION_CONFIG.supplemental_entities.items():
        dictionary.setdefault(filename, [dict(column) for column in columns])
    for filename, overrides in SILVER_TYPE_OVERRIDES.items():
        by_name = {column["column_name"]: column for column in dictionary.get(filename, [])}
        for column_name, data_type in overrides.items():
            if column_name not in by_name:
                raise ValueError(f"Silver type override references unknown column {filename}.{column_name}")
            by_name[column_name]["data_type"] = data_type
    for column in dictionary.get("client_master.csv", []):
        if column["column_name"] == "is_active":
            column["data_type"] = "BOOLEAN"
    manpower = dictionary.get("metro_skilled_manpower_master.csv", [])
    for derived_name, anchor_name in (("designation", "full_name"),
                                     ("annual_payroll_sar", "monthly_payroll_sar")):
        derived = next((column for column in manpower if column["column_name"] == derived_name), None)
        if derived is not None:
            manpower.remove(derived)
            anchor = next((index for index, column in enumerate(manpower)
                           if column["column_name"] == anchor_name), None)
            if anchor is None:
                raise ValueError(f"{anchor_name} missing from Metro manpower dictionary")
            manpower.insert(anchor + 1, derived)
    return dictionary


def source_and_target(filename: str) -> tuple[str, str]:
    stem = Path(filename).stem
    source = f"{stem}_bronze"
    if stem in {"client_master", "project_site_master"}:
        return source, f"{stem}_silver"
    silver_stem = stem if stem.startswith("metro_") else f"metro_{stem}"
    return source, f"{silver_stem}_silver"


def key_columns(filename: str, columns: list[dict[str, str]]) -> tuple[str, ...]:
    override = METRO_KEY_OVERRIDES.get(filename)
    if override:
        return override
    declared = tuple(
        col["column_name"]
        for col in columns
        if col.get("key_type", "").strip().upper() == "PRIMARY KEY"
    )
    if not declared:
        raise ValueError(f"No verified or configured business key for {filename}")
    return declared
