"""Metro Silver entity ordering, keys, and technical columns."""

import csv
from pathlib import Path

from raqwani_etl.divisions.metro_construction.entities import DIVISION_CONFIG

DIVISION = "Metro Construction and Maintenance"
CHUNK_SIZE_DEFAULT = 5000
TRANSFORMATION_VERSION = "metro-v3-metro-date-order"
TECHNICAL_COLUMNS = {
    "ingested_at": "DATETIME(6) NOT NULL",
    "updated_at": "DATETIME(6) NOT NULL",
    "source_table": "VARCHAR(128) NOT NULL",
    "row_hash": "CHAR(64) NOT NULL",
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
    for filename, columns in DIVISION_CONFIG.supplemental_entities.items():
        dictionary.setdefault(filename, [dict(column) for column in columns])
    return dictionary


def source_and_target(filename: str) -> tuple[str, str]:
    stem = Path(filename).stem
    source = f"{stem}_bronze"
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
