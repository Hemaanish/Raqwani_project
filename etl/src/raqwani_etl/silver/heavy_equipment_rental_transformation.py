"""Rental entity order, typed conversion, meter, contract, and timesheet checks."""

import re
from datetime import date
from decimal import Decimal

from raqwani_etl.silver import metro as shared

DIVISION_NAME = "Heavy Equipment Rental"
TARGET_PREFIX = "rental"
TRANSFORMATION_VERSION = "rental-silver-v1-mixed-date-guard"
LOAD_ORDER = (
    "client_master.csv", "project_site_master.csv", "equipment_category_master.csv",
    "equipment_type_master.csv", "yard_location_master.csv", "equipment_operator_master.csv",
    "equipment_fleet_master.csv", "rental_contract_header.csv", "rental_contract_lines.csv",
    "equipment_maintenance_log.csv", "daily_equipment_timesheet.csv", "rental_billing_invoice.csv",
)
KEY_OVERRIDES = {
    "equipment_fleet_master.csv": ("equipment_id",),
    "rental_contract_header.csv": ("contract_id",),
}
def transform_value(value, data_type, field):
    if data_type.strip().upper() != "DATE" or not isinstance(value, str):
        return shared.convert_value(value, data_type)
    text = value.strip()
    match = re.fullmatch(r"(\d{1,2})([-/])(\d{1,2})\2(\d{4})", text)
    if match and match.group(2) == "-":
        first, second, year = int(match.group(1)), int(match.group(3)), int(match.group(4))
        if first <= 12 and second <= 12:
            raise ValueError("ambiguous rental date order; numeric date has both day and month <= 12")
        day, month = (first, second) if first > 12 else (second, first)
        return date(year, month, day)
    # Rental slash dates were profiled as day/month/year; ISO and named dates
    # are parsed by the shared parser. Invalid values still fail explicitly.
    return shared.convert_value(value, data_type)


def validate_row(values, filename):
    findings = []
    stem = filename.removesuffix(".csv")
    if stem == "rental_contract_header":
        start, end = values.get("contract_start_date"), values.get("contract_end_date")
        if start and end and start > end:
            findings.append(("RENTAL_CONTRACT_DATE_ORDER", "ERROR", "contract_start_date is after contract_end_date"))
    if stem == "daily_equipment_timesheet":
        for field in ("start_hour_meter", "end_hour_meter", "regular_operating_hours", "overtime_hours", "standby_hours", "breakdown_downtime_hours"):
            if values.get(field) is not None and values[field] < 0:
                findings.append(("RENTAL_TIMESHEET_NEGATIVE", "ERROR", f"{field} cannot be negative"))
        start, end = values.get("start_hour_meter"), values.get("end_hour_meter")
        if start is not None and end is not None and end < start:
            findings.append(("RENTAL_METER_ORDER", "ERROR", "end_hour_meter is below start_hour_meter"))
    if stem == "rental_billing_invoice":
        subtotal, vat, total = (values.get("subtotal_amount_sar"), values.get("vat_15_percent_sar"), values.get("total_invoice_amount_sar"))
        if all(value is not None for value in (subtotal, vat, total)) and (subtotal + vat).quantize(Decimal("0.01")) != total.quantize(Decimal("0.01")):
            findings.append(("RENTAL_INVOICE_TOTAL_RECON", "WARN", "subtotal plus VAT differs from invoice total"))
    return findings
