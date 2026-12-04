"""Canonical column mappings for master tables shared across divisions."""

from __future__ import annotations


def _columns(table: str, fields: tuple[tuple[str, str], ...], key: str) -> tuple[dict[str, str], ...]:
    return tuple(
        {
            "table_name": table,
            "column_name": name,
            "data_type": data_type,
            "key_type": "PRIMARY KEY" if name == key else "ATTRIBUTE",
            "is_nullable": "YES" if name in {
                "project_lead_manager_designation", "project_lead_manager_name"
            } else "NO",
        }
        for name, data_type in fields
    )


SHARED_MASTER_COLUMNS = {
    "client_master.csv": _columns("client_master.csv", (
        ("client_id", "VARCHAR(50)"),
        ("client_name", "VARCHAR(255)"),
        ("arabic_name", "VARCHAR(255)"),
        ("client_category", "VARCHAR(255)"),
        ("cr_number", "VARCHAR(20)"),
        ("vat_registration_number", "VARCHAR(15)"),
        ("aramco_vendor_id", "VARCHAR(20)"),
        ("headquarters_city", "VARCHAR(255)"),
        ("country", "VARCHAR(255)"),
        ("payment_terms", "VARCHAR(255)"),
        ("credit_limit_sar", "DECIMAL(18,2)"),
        ("is_active", "BOOLEAN"),
    ), "client_id"),
    "project_site_master.csv": _columns("project_site_master.csv", (
        ("project_site_id", "VARCHAR(50)"),
        ("project_name", "VARCHAR(255)"),
        ("client_id", "VARCHAR(50)"),
        ("epc_contractor_id", "VARCHAR(255)"),
        ("site_type", "VARCHAR(255)"),
        ("region", "VARCHAR(255)"),
        ("nearest_city", "VARCHAR(255)"),
        ("gps_coordinates", "VARCHAR(255)"),
        ("operating_yard_id", "VARCHAR(50)"),
        ("project_lead_manager_designation", "VARCHAR(100)"),
        ("project_lead_manager_name", "VARCHAR(255)"),
        ("status", "VARCHAR(50)"),
    ), "project_site_id"),
}
