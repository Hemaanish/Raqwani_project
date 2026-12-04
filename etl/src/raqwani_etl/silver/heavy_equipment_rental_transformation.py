"""Heavy Equipment Rental Silver standardization and validation rules."""

import re
from datetime import date
from decimal import Decimal

from raqwani_etl.silver import shared

DIVISION_NAME = "Heavy Equipment Rental"
TARGET_PREFIX = "rental"
TRANSFORMATION_VERSION = "rental-silver-v3-standardized-rental-rules-with-bridges"
BRIDGE_SPECS = (
    {
        "source_table": "rental_equipment_category_master_silver",
        "source_key": "category_id",
        "source_column": "supported_brands",
        "target_table": "rental_category_brand_silver",
        "target_column": "brand_name",
    },
    {
        "source_table": "rental_equipment_type_master_silver",
        "source_key": "type_id",
        "source_column": "typical_applications",
        "target_table": "rental_equipment_type_application_silver",
        "target_column": "application_name",
    },
)
LOAD_ORDER = (
    "client_master.csv", "project_site_master.csv", "equipment_category_master.csv",
    "equipment_type_master.csv", "yard_location_master.csv", "equipment_operator_master.csv",
    "equipment_fleet_master.csv", "rental_contract_header.csv", "rental_contract_lines.csv",
    "equipment_maintenance_log.csv", "daily_equipment_timesheet.csv", "rental_billing_invoice.csv",
)
KEY_OVERRIDES = {
    "equipment_fleet_master.csv": ("equipment_id",),
    "rental_contract_header.csv": ("contract_id",),
    "daily_equipment_timesheet.csv": ("timesheet_id",),
}

BOOLEAN_FIELDS = {
    "is_active", "has_subtypes", "client_supervisor_sign_off",
}
NUMERIC_ID_FIELDS = {"vat_registration_number", "cr_number", "national_iqama_id"}
CURRENCY_FIELDS = {
    "credit_limit_sar", "agreed_rate_sar", "overtime_hourly_rate_sar",
    "mobilization_charge_sar", "demobilization_charge_sar",
    "base_rental_amount_sar", "overtime_amount_sar", "mobilization_amount_sar",
    "subtotal_amount_sar", "vat_15_percent_sar", "total_invoice_amount_sar",
    "parts_cost_sar", "labor_cost_sar", "total_cost_sar",
}
TITLE_FIELDS = {
    "region", "nearest_city", "status", "yard_name", "city", "yard_type",
    "category_name", "tagline", "full_name", "aramco_cert_level", "maintenance_type",
    "maintenance_status", "billing_cycle", "payment_terms", "contract_status",
    "rate_type", "line_status", "payment_status", "equipment_name",
    "availability_status", "ownership_status",
}
UPPER_FIELDS = {"type_code", "chassis_vin_number", "plate_asset_tag", "aramco_sticker_no"}

DERIVED_COLUMNS = {
    "client_master.csv": ({
        "table_name": "client_master.csv", "column_name": "payment_terms_days",
        "data_type": "INT", "is_nullable": "YES",
    },),
    "project_site_master.csv": (
        {"table_name": "project_site_master.csv", "column_name": "latitude", "data_type": "DECIMAL(10,6)", "is_nullable": "YES"},
        {"table_name": "project_site_master.csv", "column_name": "longitude", "data_type": "DECIMAL(10,6)", "is_nullable": "YES"},
    ),
    "equipment_category_master.csv": ({
        "table_name": "equipment_category_master.csv", "column_name": "is_aramco_cert_required",
        "data_type": "BOOLEAN", "is_nullable": "YES",
    },),
    "equipment_operator_master.csv": ({
        "table_name": "equipment_operator_master.csv", "column_name": "is_cert_valid",
        "data_type": "BOOLEAN", "is_nullable": "YES",
    },),
    "equipment_fleet_master.csv": ({
        "table_name": "equipment_fleet_master.csv", "column_name": "is_site_ready",
        "data_type": "BOOLEAN", "is_nullable": "YES",
    }, {
        "table_name": "equipment_fleet_master.csv", "column_name": "capacity_unit_code",
        "data_type": "VARCHAR(20)", "is_nullable": "YES",
    }, {
        "table_name": "equipment_fleet_master.csv", "column_name": "capacity_unit_qualifier",
        "data_type": "VARCHAR(50)", "is_nullable": "YES",
    },),
    "daily_equipment_timesheet.csv": (
        {"table_name": "daily_equipment_timesheet.csv", "column_name": "permit_issuer", "data_type": "VARCHAR(50)", "is_nullable": "YES"},
        {"table_name": "daily_equipment_timesheet.csv", "column_name": "permit_site_code", "data_type": "VARCHAR(50)", "is_nullable": "YES"},
        {"table_name": "daily_equipment_timesheet.csv", "column_name": "permit_type", "data_type": "VARCHAR(50)", "is_nullable": "YES"},
        {"table_name": "daily_equipment_timesheet.csv", "column_name": "permit_seq", "data_type": "VARCHAR(50)", "is_nullable": "YES"},
        {"table_name": "daily_equipment_timesheet.csv", "column_name": "idle_creep_hours", "data_type": "DECIMAL(10,2)", "is_nullable": "YES"},
    ),
    "rental_billing_invoice.csv": (
        {"table_name": "rental_billing_invoice.csv", "column_name": "vat_variance_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "YES"},
        {"table_name": "rental_billing_invoice.csv", "column_name": "tax_audit_status", "data_type": "VARCHAR(50)", "is_nullable": "YES"},
    ),
}

COLUMN_TYPE_OVERRIDES = {
    "client_master.csv": {"is_active": "BOOLEAN"},
    "equipment_category_master.csv": {"has_subtypes": "BOOLEAN"},
    "daily_equipment_timesheet.csv": {"client_supervisor_sign_off": "BOOLEAN"},
    "yard_location_master.csv": {"capacity_sqm": "DECIMAL(12,2)"},
    "equipment_operator_master.csv": {"national_iqama_id": "VARCHAR(10)"},
    "equipment_fleet_master.csv": {
        "capacity_value": "DECIMAL(12,2)", "year_of_manufacture": "INT",
        "aramco_sticker_expiry": "DATE", "third_party_cert_expiry": "DATE",
    },
}

DEDUP_ORDER_DIRECTION = "DESC"
ALLOW_CONFLICTING_DUPLICATE_FILES = {"daily_equipment_timesheet.csv"}


def _clean_numeric_id(value):
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.upper() in {"NULL", "NONE", "NAN"}:
        return None
    if re.fullmatch(r"\d+(?:\.\d+)?[eE][+-]?\d+", text):
        text = format(Decimal(text), "f").split(".")[0]
    elif re.fullmatch(r"\d+\.0+", text):
        text = text.split(".")[0]
    return re.sub(r"[\s-]", "", text)


def _clean_text(value):
    return re.sub(r"\s+", " ", str(value).strip())


def _as_boolean(value):
    normalized = str(value).strip().upper()
    if normalized in {"TRUE", "T", "YES", "Y", "1"}:
        return 1
    if normalized in {"FALSE", "F", "NO", "N", "0"}:
        return 0
    raise ValueError(f"invalid Boolean value: {value!r}")


def transform_value(value, data_type, field):
    if field in BOOLEAN_FIELDS:
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValueError("Boolean value is required")
        return _as_boolean(value)
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    if field in NUMERIC_ID_FIELDS:
        return _clean_numeric_id(value)
    if isinstance(value, str):
        value = _clean_text(value)
        if field == "client_ses_or_po_number":
            value = value.replace(" ", "")
        if field in UPPER_FIELDS:
            value = value.upper()
        elif field in TITLE_FIELDS:
            value = value.title()
    if field in CURRENCY_FIELDS and isinstance(value, str):
        value = re.sub(r"[^0-9.-]", "", value)
    if data_type.strip().upper() == "DATE" and isinstance(value, str):
        numeric = re.fullmatch(r"(\d{1,2})-(\d{1,2})-(\d{4})", value.strip())
        if numeric:
            first, second, year = (int(part) for part in numeric.groups())
            # Rental exports contain MM-DD values, plus unambiguous DD-MM
            # values whose first component is greater than 12.
            if first > 12:
                return date(year, second, first)
            return date(year, first, second)
    return shared.convert_value(value, data_type)


def conversion_failure(field, exc):
    if field in BOOLEAN_FIELDS:
        return "RULE_INVALID_BOOLEAN", "ERROR"
    if field == "derived":
        return "RULE_INVALID_DERIVED_VALUE", "ERROR"
    if "date" in field.lower() or "expiry" in field.lower():
        return "RULE_INVALID_DATE", "ERROR"
    return "TYPE_CONVERSION", "ERROR"


def _decimal(values, field):
    value = values.get(field)
    return Decimal(str(value)) if value is not None else None


def _standardize_capacity_unit(value):
    text = re.sub(r"\s+", " ", str(value or "").strip()).casefold()
    mappings = {
        "ton": ("TON", "Base"),
        "ton operating weight": ("TON", "Operating Weight"),
        "ton roc": ("TON", "ROC"),
        "m3": ("M3", "Base"),
        "m3 bucket": ("M3", "Bucket"),
        "m3 loader": ("M3", "Loader"),
        "feet blade": ("FT", "Blade"),
        "meter": ("M", "Reach / Height"),
        "liter": ("L", "Tank Volume"),
        "nm3/hr": ("NM3/HR", "Flow Rate"),
        "kva": ("KVA", "Power"),
        "passenger": ("PAX", "Capacity"),
        "patient stretcher": ("STRETCHER", "Capacity"),
    }
    return mappings.get(text, (None, None))


def derive_values(values, filename):
    stem = filename.removesuffix(".csv")
    if stem == "client_master":
        match = re.search(r"(\d+)", str(values.get("payment_terms", "")))
        return {"payment_terms_days": int(match.group(1)) if match else None}
    if stem == "project_site_master":
        text = str(values.get("gps_coordinates") or "")
        parts = [part.strip() for part in text.split(",")]
        return {
            "latitude": Decimal(parts[0]) if len(parts) == 2 and parts[0] else None,
            "longitude": Decimal(parts[1]) if len(parts) == 2 and parts[1] else None,
        }
    if stem == "equipment_category_master":
        text = str(values.get("operator_certification_required") or "").lower()
        return {"is_aramco_cert_required": 1 if "aramco" in text else 0}
    if stem == "equipment_operator_master":
        expiry = values.get("cert_expiry_date")
        return {"is_cert_valid": 1 if expiry is not None and expiry >= date.today() else 0}
    if stem == "equipment_fleet_master":
        expiry_1, expiry_2 = values.get("aramco_sticker_expiry"), values.get("third_party_cert_expiry")
        ready = all(expiry is not None and expiry >= date.today() for expiry in (expiry_1, expiry_2))
        unit_code, qualifier = _standardize_capacity_unit(values.get("capacity_unit"))
        return {"is_site_ready": 1 if ready and str(values.get("availability_status", "")).lower() != "maintenance" else 0, "capacity_unit_code": unit_code, "capacity_unit_qualifier": qualifier}
    if stem == "daily_equipment_timesheet":
        permit = str(values.get("client_work_permit_number") or "")
        parts = [part.strip() for part in permit.split("-")]
        reg = _decimal(values, "regular_operating_hours") or Decimal("0")
        overtime = _decimal(values, "overtime_hours") or Decimal("0")
        start, end = _decimal(values, "start_hour_meter"), _decimal(values, "end_hour_meter")
        idle = max(Decimal("0"), (end - start) - (reg + overtime)) if start is not None and end is not None else None
        return {
            "permit_issuer": parts[0] if len(parts) > 0 else None,
            "permit_site_code": parts[1] if len(parts) > 1 else None,
            "permit_type": parts[2] if len(parts) > 2 else None,
            "permit_seq": parts[3] if len(parts) > 3 else None,
            "idle_creep_hours": idle,
        }
    if stem == "rental_billing_invoice":
        subtotal, vat, total = (_decimal(values, name) for name in (
            "subtotal_amount_sar", "vat_15_percent_sar", "total_invoice_amount_sar"))
        variance = (vat - (subtotal * Decimal("0.15")).quantize(Decimal("0.01"))) if subtotal is not None and vat is not None else None
        status = "PASS" if subtotal is not None and vat is not None and total is not None and abs(variance) <= Decimal("0.02") and abs(total - subtotal - vat) <= Decimal("0.02") else "FAIL"
        return {"vat_variance_sar": variance, "tax_audit_status": status}
    return {}


def validate_row(values, filename):
    findings = []
    stem = filename.removesuffix(".csv")
    def nonnegative(fields, rule):
        for field in fields:
            if values.get(field) is not None and values[field] < 0:
                findings.append((rule, "ERROR", f"{field} cannot be negative"))

    if stem == "client_master":
        if values.get("client_id") and not re.fullmatch(r"CLI-[0-9]+", values["client_id"]):
            findings.append(("RULE_CLIENT_ID_FORMAT", "ERROR", "client_id must match CLI-[0-9]+"))
        if values.get("cr_number") and not re.fullmatch(r"[0-9]{10}", values["cr_number"]):
            findings.append(("RULE_CR_FORMAT", "ERROR", "cr_number must contain 10 digits"))
        vat = values.get("vat_registration_number")
        if vat and not re.fullmatch(r"3[0-9]{13}3", vat):
            severity = "WARN" if re.fullmatch(r"3[0-9]{14}", vat) else "ERROR"
            rule = "RULE_VAT_TRUNCATED_BY_EXCEL" if severity == "WARN" else "RULE_VAT_FORMAT"
            findings.append((rule, severity, "vat_registration_number must match 3 plus 13 digits plus 3"))
        nonnegative(("credit_limit_sar",), "RULE_NEGATIVE_AMOUNT")
        payment_terms = values.get("payment_terms")
        payment_days = values.get("payment_terms_days")
        if payment_terms and (payment_days is None or not re.fullmatch(r"Net [0-9]+", payment_terms)):
            findings.append(("RULE_PAYMENT_TERMS_FORMAT", "ERROR", "payment_terms must use the Net N format"))
        if payment_days is not None and not 0 <= payment_days <= 365:
            findings.append(("RULE_PAYMENT_TERMS_RANGE", "ERROR", "payment_terms_days must be between 0 and 365"))
    elif stem == "project_site_master":
        latitude, longitude = values.get("latitude"), values.get("longitude")
        if latitude is not None and not Decimal("16.0") <= latitude <= Decimal("33.0"):
            findings.append(("RULE_GPS_BOUNDS", "ERROR", "latitude is outside KSA bounds"))
        if longitude is not None and not Decimal("34.0") <= longitude <= Decimal("56.0"):
            findings.append(("RULE_GPS_BOUNDS", "ERROR", "longitude is outside KSA bounds"))
        if values.get("status") not in {"Active", "Completed", "On Hold", None}:
            findings.append(("RULE_PROJECT_STATUS", "ERROR", "invalid project status"))
    elif stem == "yard_location_master":
        if values.get("capacity_sqm") is not None and values["capacity_sqm"] <= 0:
            findings.append(("RULE_YARD_CAPACITY", "ERROR", "capacity_sqm must be positive"))
    elif stem == "equipment_operator_master":
        iqama = values.get("national_iqama_id")
        if iqama and not re.fullmatch(r"[12][0-9]{9}", iqama):
            findings.append(("RULE_IQAMA_FORMAT", "ERROR", "national_iqama_id must be a Saudi 10-digit ID"))
        if values.get("status") not in {"Active", "On Leave", "Inactive", None}:
            findings.append(("RULE_OPERATOR_STATUS", "ERROR", "invalid operator status"))
    elif stem == "equipment_fleet_master":
        nonnegative(("capacity_value",), "RULE_FLEET_CAPACITY")
        for field in ("base_hourly_rate_sar", "base_daily_rate_sar", "base_monthly_rate_sar"):
            if values.get(field) is not None and values[field] < 0:
                findings.append(("RULE_FLEET_RATE", "ERROR", f"{field} cannot be negative"))
        hourly, daily, monthly = (values.get(field) for field in ("base_hourly_rate_sar", "base_daily_rate_sar", "base_monthly_rate_sar"))
        if hourly is not None and hourly <= 0:
            findings.append(("RULE_FLEET_HOURLY_RATE_POSITIVE", "ERROR", "base_hourly_rate_sar must be greater than zero"))
        if hourly is not None and daily is not None and daily < hourly:
            findings.append(("RULE_FLEET_RATE_ORDER", "ERROR", "daily rate is below hourly rate"))
        if daily is not None and monthly is not None and monthly < daily:
            findings.append(("RULE_FLEET_RATE_ORDER", "ERROR", "monthly rate is below daily rate"))
        year = values.get("year_of_manufacture")
        if year is not None and not 1995 <= year <= date.today().year:
            findings.append(("RULE_MANUFACTURE_YEAR", "ERROR", "year_of_manufacture is outside allowed range"))
        if values.get("availability_status") not in {"Available", "Not Available", "Maintenance", None}:
            findings.append(("RULE_AVAILABILITY_STATUS", "ERROR", "invalid availability_status"))
    if stem == "rental_contract_header":
        start, end = values.get("contract_start_date"), values.get("contract_end_date")
        if start and end and start > end:
            findings.append(("RULE_CONTRACT_DATE_ORDER", "ERROR", "contract_start_date is after contract_end_date"))
        if values.get("billing_cycle") not in {"Monthly", "Weekly", None}:
            findings.append(("RULE_BILLING_CYCLE", "ERROR", "invalid billing_cycle"))
        if values.get("contract_status") not in {"Active", "Completed", "Terminated", None}:
            findings.append(("RULE_CONTRACT_STATUS", "ERROR", "invalid contract_status"))
    if stem == "rental_contract_lines":
        nonnegative(("agreed_rate_sar", "overtime_hourly_rate_sar", "mobilization_charge_sar", "demobilization_charge_sar"), "RULE_CONTRACT_LINE_AMOUNT")
        if values.get("agreed_rate_sar") is not None and values["agreed_rate_sar"] <= 0:
            findings.append(("RULE_AGREED_RATE_POSITIVE", "ERROR", "agreed_rate_sar must be greater than zero"))
        if values.get("rate_type") not in {"Hourly", "Daily", "Monthly", None}:
            findings.append(("RULE_RATE_TYPE", "ERROR", "invalid rate_type"))
    if stem == "daily_equipment_timesheet":
        fields = ("start_hour_meter", "end_hour_meter", "regular_operating_hours", "overtime_hours", "standby_hours", "breakdown_downtime_hours")
        nonnegative(fields, "RULE_TIMESHEET_NEGATIVE")
        start, end = values.get("start_hour_meter"), values.get("end_hour_meter")
        if start is not None and end is not None and end < start:
            findings.append(("RULE_METER_ORDER", "ERROR", "end_hour_meter is below start_hour_meter"))
        for field, maximum in (("regular_operating_hours", Decimal("10")), ("overtime_hours", Decimal("16"))):
            if values.get(field) is not None and values[field] > maximum:
                findings.append(("RULE_TIMESHEET_HOURS_RANGE", "ERROR", f"{field} exceeds allowed maximum"))
        total_hours = sum((values.get(field) or Decimal("0") for field in ("regular_operating_hours", "overtime_hours", "standby_hours", "breakdown_downtime_hours")), Decimal("0"))
        if total_hours > Decimal("24.0"):
            findings.append(("RULE_TIMESHEET_24_HOURS", "ERROR", "daily hours exceed 24"))
    if stem == "rental_billing_invoice":
        nonnegative((
            "base_rental_amount_sar", "overtime_amount_sar", "mobilization_amount_sar",
            "subtotal_amount_sar", "vat_15_percent_sar", "total_invoice_amount_sar",
        ), "RULE_INVOICE_AMOUNT_NEGATIVE")
        base, overtime, mobilization, subtotal = (values.get(field) for field in ("base_rental_amount_sar", "overtime_amount_sar", "mobilization_amount_sar", "subtotal_amount_sar"))
        vat, total = values.get("vat_15_percent_sar"), values.get("total_invoice_amount_sar")
        if all(value is not None for value in (base, overtime, mobilization, subtotal)) and abs(base + overtime + mobilization - subtotal) > Decimal("0.05"):
            findings.append(("RULE_INVOICE_SUBTOTAL_RECON", "ERROR", "invoice components differ from subtotal"))
        if all(value is not None for value in (subtotal, vat)) and abs(vat - (subtotal * Decimal("0.15")).quantize(Decimal("0.01"))) > Decimal("0.02"):
            findings.append(("RULE_INVOICE_VAT_RECON", "ERROR", "VAT differs from 15 percent of subtotal"))
        if all(value is not None for value in (subtotal, vat, total)) and abs(total - subtotal - vat) > Decimal("0.02"):
            findings.append(("RULE_INVOICE_TOTAL_RECON", "ERROR", "total differs from subtotal plus VAT"))
        if values.get("payment_status") not in {"Paid", "Pending", "Overdue", None}:
            findings.append(("RULE_PAYMENT_STATUS", "ERROR", "invalid payment_status"))
    if stem == "equipment_maintenance_log":
        nonnegative(("parts_cost_sar", "labor_cost_sar", "downtime_days", "hour_meter_at_service"), "RULE_MAINTENANCE_NEGATIVE")
        parts, labor, total = (values.get(field) for field in ("parts_cost_sar", "labor_cost_sar", "total_cost_sar"))
        if all(value is not None for value in (parts, labor, total)) and abs(parts + labor - total) > Decimal("0.05"):
            findings.append(("RULE_MAINTENANCE_COST_RECON", "ERROR", "parts plus labor differs from total cost"))
    return findings
