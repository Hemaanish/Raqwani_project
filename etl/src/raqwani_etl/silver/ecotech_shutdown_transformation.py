"""Ecotech table order, normalization, and business validation rules."""

from decimal import Decimal

from raqwani_etl.silver import metro as shared

DIVISION_NAME = "Ecotech Shutdown and Industrial Services"
TARGET_PREFIX = "ecotech"
TRANSFORMATION_VERSION = "ecotech-silver-v1"
LOAD_ORDER = (
    "client_master.csv", "project_site_master.csv", "ecotech_service_discipline_master.csv",
    "ecotech_cleanliness_standard_master.csv", "ecotech_chemical_and_pigging_catalog.csv",
    "ecotech_specialized_fleet_master.csv", "ecotech_turnaround_project_master.csv",
    "ecotech_work_order_header.csv", "ecotech_service_execution_job_lines.csv",
    "ecotech_job_chemical_consumption_lines.csv", "ecotech_equipment_mobilization_note.csv",
    "ecotech_lab_test_and_inspection_log.csv", "ecotech_sales_invoice.csv",
)
KEY_OVERRIDES = {
    "ecotech_job_chemical_consumption_lines.csv": ("consumption_line_id",),
    "ecotech_chemical_and_pigging_catalog.csv": ("item_id",),
    "ecotech_cleanliness_standard_master.csv": ("standard_code",),
    "ecotech_specialized_fleet_master.csv": ("equipment_id",),
    "ecotech_turnaround_project_master.csv": ("project_id",),
}

# The CSV dictionary labels this measurement as text, while the Ecotech ER
# diagram defines it as a numeric moisture reading. Keep this correction
# Silver-only so Bronze continues preserving the original source text.
COLUMN_TYPE_OVERRIDES = {
    "ecotech_lab_test_and_inspection_log.csv": {
        "moisture_content_karl_fischer_ppm": "DECIMAL(14,2)",
    },
}
def transform_value(value, data_type, field):
    return shared.convert_value(value, data_type)


def validate_row(values, filename):
    findings = []
    stem = filename.removesuffix(".csv")
    if stem == "ecotech_work_order_header":
        start, end = values.get("start_date"), values.get("end_date")
        if start and end and start > end:
            findings.append(("ECOTECH_WORK_ORDER_DATE_ORDER", "ERROR", "start_date is after end_date"))
    if stem == "ecotech_lab_test_and_inspection_log":
        for field in ("particle_count_4um_per_ml", "particle_count_6um_per_ml", "particle_count_14um_per_ml", "moisture_content_karl_fischer_ppm"):
            if values.get(field) is not None and values[field] < 0:
                findings.append(("ECOTECH_TEST_NEGATIVE", "ERROR", f"{field} cannot be negative"))
    if stem == "ecotech_job_chemical_consumption_lines":
        for field in ("dosage_quantity_liters_or_kg", "unit_cost_sar", "total_chemical_cost_sar"):
            if values.get(field) is not None and values[field] < 0:
                findings.append(("ECOTECH_CHEMICAL_NEGATIVE", "ERROR", f"{field} cannot be negative"))
    if stem == "ecotech_sales_invoice":
        subtotal, vat, total = (values.get("subtotal_amount_sar"), values.get("vat_15_percent_sar"), values.get("total_invoice_amount_sar"))
        if all(value is not None for value in (subtotal, vat, total)) and (subtotal + vat).quantize(Decimal("0.01")) != total.quantize(Decimal("0.01")):
            findings.append(("ECOTECH_INVOICE_TOTAL_RECON", "WARN", "subtotal plus VAT differs from invoice total"))
    return findings
