"""Healthcare entity order, value normalization, and compliance-oriented checks."""

from decimal import Decimal

from raqwani_etl.silver import metro as shared

DIVISION_NAME = "Healthcare and Medical Supplies"
TARGET_PREFIX = "medical"
TRANSFORMATION_VERSION = "medical-silver-v2-calibration-due-date"
LOAD_ORDER = (
    "client_master.csv", "project_site_master.csv", "medical_category_master.csv",
    "medical_product_catalog.csv", "medical_service_catalog.csv", "medical_contract_header.csv",
    "medical_batch_inventory.csv", "medical_ambulance_clinic_fleet.csv",
    "medical_biomedical_service_log.csv", "medical_order_and_deployment_lines.csv",
    "medical_dispatch_delivery_note.csv", "medical_sales_invoice.csv",
)
KEY_OVERRIDES = {
    "medical_contract_header.csv": ("contract_id",),
    "medical_ambulance_clinic_fleet.csv": ("unit_id",),
}
COLUMN_TYPE_OVERRIDES = {
    "medical_biomedical_service_log.csv": {
        "next_calibration_due": "DATE",
    },
}
def transform_value(value, data_type, field):
    return shared.convert_value(value, data_type)


def validate_row(values, filename):
    findings = []
    stem = filename.removesuffix(".csv")
    if stem == "medical_batch_inventory":
        manufactured, expiry = values.get("manufacture_date"), values.get("expiry_date")
        if manufactured and expiry and manufactured > expiry:
            findings.append(("MEDICAL_BATCH_DATE_ORDER", "ERROR", "manufacture_date is after expiry_date"))
        qty = values.get("batch_quantity")
        if qty is not None and qty < 0:
            findings.append(("MEDICAL_BATCH_NEGATIVE_QTY", "ERROR", "batch_quantity cannot be negative"))
    if stem == "medical_biomedical_service_log":
        calibrated, due = values.get("calibration_date"), values.get("next_calibration_due")
        if calibrated and due and calibrated > due:
            findings.append(("MEDICAL_CALIBRATION_DATE_ORDER", "ERROR", "calibration_date is after next_calibration_due"))
    if stem == "medical_sales_invoice":
        subtotal, vat, total = (values.get("subtotal_amount_sar"), values.get("vat_15_percent_sar"), values.get("total_invoice_amount_sar"))
        if all(value is not None for value in (subtotal, vat, total)) and (subtotal + vat).quantize(Decimal("0.01")) != total.quantize(Decimal("0.01")):
            findings.append(("MEDICAL_INVOICE_TOTAL_RECON", "WARN", "subtotal plus VAT differs from invoice total"))
    return findings
