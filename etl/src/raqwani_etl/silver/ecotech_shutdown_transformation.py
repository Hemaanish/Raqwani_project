"""Ecotech Silver normalization, derived fields, and data quality rules."""

import re
import os
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

import pymysql
from pymysql.cursors import DictCursor

from raqwani_etl.config.settings import Settings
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
    "client_master.csv": ("client_id",),
    "project_site_master.csv": ("project_site_id",),
    "ecotech_service_discipline_master.csv": ("discipline_code",),
    "ecotech_cleanliness_standard_master.csv": ("standard_code",),
    "ecotech_chemical_and_pigging_catalog.csv": ("item_id",),
    "ecotech_specialized_fleet_master.csv": ("equipment_id",),
    "ecotech_turnaround_project_master.csv": ("project_id",),
    "ecotech_work_order_header.csv": ("work_order_id",),
    "ecotech_service_execution_job_lines.csv": ("job_line_id",),
    "ecotech_job_chemical_consumption_lines.csv": ("consumption_line_id",),
    "ecotech_equipment_mobilization_note.csv": ("mobilization_note_id",),
    "ecotech_lab_test_and_inspection_log.csv": ("test_id",),
    "ecotech_sales_invoice.csv": ("invoice_id",),
}

# These two shared-master derived fields are already part of the shared Silver
# DDL. Division-specific derived fields from the supplied proposal are not in
# the current Ecotech target DDL, so they cannot safely be inserted here.
DERIVED_COLUMNS = {
    "client_master.csv": ({
        "table_name": "client_master.csv", "column_name": "payment_terms_days",
        "data_type": "INT", "is_nullable": "YES",
    },),
    "project_site_master.csv": (
        {"table_name": "project_site_master.csv", "column_name": "latitude", "data_type": "DECIMAL(10,6)", "is_nullable": "YES"},
        {"table_name": "project_site_master.csv", "column_name": "longitude", "data_type": "DECIMAL(10,6)", "is_nullable": "YES"},
    ),
    "ecotech_chemical_and_pigging_catalog.csv": (
        {"table_name": "ecotech_chemical_and_pigging_catalog.csv", "column_name": "gross_unit_margin_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "YES"},
        {"table_name": "ecotech_chemical_and_pigging_catalog.csv", "column_name": "needs_reorder", "data_type": "BOOLEAN", "is_nullable": "YES"},
        {"table_name": "ecotech_chemical_and_pigging_catalog.csv", "column_name": "is_hazmat_controlled", "data_type": "BOOLEAN", "is_nullable": "YES"},
        {"table_name": "ecotech_chemical_and_pigging_catalog.csv", "column_name": "uom_code", "data_type": "VARCHAR(10)", "is_nullable": "YES"},
        {"table_name": "ecotech_chemical_and_pigging_catalog.csv", "column_name": "pack_conversion_qty", "data_type": "DECIMAL(14,2)", "is_nullable": "YES"},
        {"table_name": "ecotech_chemical_and_pigging_catalog.csv", "column_name": "base_unit_code", "data_type": "VARCHAR(10)", "is_nullable": "YES"},
    ),
    "ecotech_specialized_fleet_master.csv": (
        {"table_name": "ecotech_specialized_fleet_master.csv", "column_name": "is_atex_zone_certified", "data_type": "BOOLEAN", "is_nullable": "YES"},
    ),
    "ecotech_work_order_header.csv": (
        {"table_name": "ecotech_work_order_header.csv", "column_name": "plant_unit_code", "data_type": "VARCHAR(50)", "is_nullable": "YES"},
        {"table_name": "ecotech_work_order_header.csv", "column_name": "loop_tag_ref", "data_type": "VARCHAR(50)", "is_nullable": "YES"},
        {"table_name": "ecotech_work_order_header.csv", "column_name": "work_order_duration_days", "data_type": "INT", "is_nullable": "YES"},
    ),
    "ecotech_service_execution_job_lines.csv": (
        {"table_name": "ecotech_service_execution_job_lines.csv", "column_name": "is_turbulent_flow_achieved", "data_type": "BOOLEAN", "is_nullable": "YES"},
    ),
    "ecotech_lab_test_and_inspection_log.csv": (
        {"table_name": "ecotech_lab_test_and_inspection_log.csv", "column_name": "is_lab_test_passed", "data_type": "BOOLEAN", "is_nullable": "YES"},
    ),
    "ecotech_sales_invoice.csv": (
        {"table_name": "ecotech_sales_invoice.csv", "column_name": "expected_vat_15_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "YES"},
        {"table_name": "ecotech_sales_invoice.csv", "column_name": "vat_variance_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "YES"},
        {"table_name": "ecotech_sales_invoice.csv", "column_name": "is_paid", "data_type": "BOOLEAN", "is_nullable": "YES"},
    ),
}
COLUMN_TYPE_OVERRIDES = {
    "client_master.csv": {"is_active": "BOOLEAN"},
    "ecotech_turnaround_project_master.csv": {"execution_year": "INT"},
    "ecotech_service_execution_job_lines.csv": {"system_volume_liters": "DECIMAL(12,2)"},
    "ecotech_lab_test_and_inspection_log.csv": {
        "moisture_content_karl_fischer_ppm": "DECIMAL(14,2)",
    },
    "ecotech_cleanliness_standard_master.csv": {
        "particle_count_range_per_100ml": "VARCHAR(512)",
    },
}

BOOLEAN_FIELDS = {"is_active"}
NUMERIC_ID_FIELDS = {"cr_number", "vat_registration_number"}
CURRENCY_FIELDS = {
    "credit_limit_sar", "total_contract_value_sar", "unit_cost_sar", "unit_price_sar",
    "daily_rate_sar", "monthly_rate_sar", "dosage_quantity_liters_or_kg",
    "total_chemical_cost_sar", "subtotal_amount_sar", "vat_15_percent_sar",
    "total_invoice_amount_sar",
}
DATE_FIELDS = {"start_date", "end_date", "sample_test_date", "invoice_date"}
TITLE_FIELDS = {
    "region", "nearest_city", "status", "work_order_status", "rental_status",
    "circuit_status", "mobilization_status", "test_verdict",
    "client_qa_inspector_name", "payment_status", "client_name",
    "project_name", "location", "lead_contractor", "chemical_name",
    "injection_stage", "equipment_name", "discipline_name", "standard_family",
    "cleanliness_level", "item_category", "item_name", "stock_status",
}
UPPER_FIELDS = {
    "discipline_code", "standard_code", "item_id", "un_hazmat_code",
    "equipment_id", "project_id", "work_order_id", "job_line_id",
    "consumption_line_id", "mobilization_note_id", "test_id", "invoice_id",
    "transport_lowbed_plate", "hazmat_chemical_permit_no",
    "site_entry_security_gate_pass", "inspector_badge_number", "zatca_qr_uuid",
}

DEDUP_ORDER_DIRECTION = "DESC"
# The laboratory specification explicitly says to retain the latest duplicate
# test_id based on Bronze ingestion time; other entities keep conflict checks.
ALLOW_CONFLICTING_DUPLICATE_FILES = {"ecotech_lab_test_and_inspection_log.csv"}

UOM_MAP = {
    "box/100": ("BOX", Decimal("100"), "EA"),
    "can (1 kg)": ("CAN", Decimal("1"), "KG"),
    "cylinder (50l)": ("CYL", Decimal("50"), "L"),
    "kg": ("KG", Decimal("1"), "KG"),
    "liter": ("L", Decimal("1"), "L"),
    "liter(s)": ("L", Decimal("1"), "L"),
    "l": ("L", Decimal("1"), "L"),
    "metric ton": ("MT", Decimal("1"), "MT"),
    "metric tons": ("MT", Decimal("1"), "MT"),
    "mt": ("MT", Decimal("1"), "MT"),
    "cubic meter": ("M3", Decimal("1"), "M3"),
    "cubic meters": ("M3", Decimal("1"), "M3"),
    "m3": ("M3", Decimal("1"), "M3"),
    "piece": ("EA", Decimal("1"), "EA"),
    "unit": ("EA", Decimal("1"), "EA"),
    "set": ("SET", Decimal("1"), "SET"),
}

_CANONICAL_TEXT = {
    "circuit_status": {
        "completed & signed off": "Completed & Signed Off",
        "in progress": "In Progress",
    },
    "injection_stage": {
        "degreasing & circulation": "Degreasing & Circulation",
        "acid pickling / passivation": "Acid Pickling / Passivation",
    },
    "payment_status": {"paid": "Paid", "pending": "Pending", "overdue": "Overdue"},
}

# Populated by ecotech_shutdown.py from the Bronze snapshot before the shared
# runner starts. Values are read-only and let row validation check references
# and rules that depend on parent work orders or sibling rows.
VALIDATION_CONTEXT = None

_CONTEXT_TABLES = {
    "client_master_bronze": ("client_id",),
    "project_site_master_bronze": ("project_site_id", "client_id"),
    "ecotech_service_discipline_master_bronze": ("discipline_code",),
    "ecotech_cleanliness_standard_master_bronze": ("standard_code",),
    "ecotech_chemical_and_pigging_catalog_bronze": ("item_id",),
    "ecotech_specialized_fleet_master_bronze": ("equipment_id", "discipline_code"),
    "ecotech_turnaround_project_master_bronze": ("project_id",),
    "ecotech_work_order_header_bronze": (
        "work_order_id", "client_id", "turnaround_project_id",
        "primary_discipline_code", "assigned_project_site_id",
    ),
    "ecotech_service_execution_job_lines_bronze": (
        "job_line_id", "work_order_id", "target_cleanliness_standard_code",
    ),
    "ecotech_job_chemical_consumption_lines_bronze": (
        "job_line_id", "item_id", "chemical_name", "injection_stage",
    ),
    "ecotech_equipment_mobilization_note_bronze": (
        "work_order_id", "client_id", "mobilized_equipment_id",
    ),
    "ecotech_lab_test_and_inspection_log_bronze": (
        "work_order_id", "standard_code", "test_verdict",
    ),
}


def set_validation_context(context):
    global VALIDATION_CONTEXT
    VALIDATION_CONTEXT = context


def _unneutralized_acid_jobs(chemical_rows, job_rows, work_orders):
    """Return acidic CHM-CLN jobs lacking a passivation/neutralization stage."""
    if chemical_rows is None or job_rows is None or work_orders is None:
        return None

    job_disciplines = {}
    for job in job_rows:
        job_id = _key(job.get("job_line_id"))
        work_order = work_orders.get(_key(job.get("work_order_id")))
        if job_id and work_order:
            job_disciplines[job_id] = _key(work_order.get("primary_discipline_code"))

    acid_jobs, neutralized_jobs = set(), set()
    for row in chemical_rows:
        job_id = _key(row.get("job_line_id"))
        if job_disciplines.get(job_id) != "DISC-CHM-CLN":
            continue
        text = f"{row.get('chemical_name') or ''} {row.get('injection_stage') or ''}".casefold()
        if "acid" in text:
            acid_jobs.add(job_id)
        if "passivat" in text or "neutraliz" in text:
            neutralized_jobs.add(job_id)
    return acid_jobs - neutralized_jobs


def load_validation_context(migrate_silver_schema: bool = False) -> dict:
    """Load Bronze references required by Ecotech's row-level FK checks.

    division_runner currently supplies validate_row with one normalized row
    only. This read-only snapshot is needed for Ecotech cross-entity rules.
    The optional schema migration adds missing derived Ecotech Silver columns.
    Silver column types are declared in the Ecotech SQL DDL.
    """
    settings = Settings.load("ecotech")
    bronze_db = os.getenv("BRONZE_DB_NAME", settings.db_name or "bronze")
    silver_db = os.getenv("SILVER_DB_NAME", "silver")
    connection = pymysql.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        charset="utf8mb4",
        autocommit=True,
        cursorclass=DictCursor,
    )
    tables = {}
    try:
        with connection.cursor() as cursor:
            if migrate_silver_schema:
                for filename, derived in DERIVED_COLUMNS.items():
                    stem = filename.removesuffix(".csv")
                    target_stem = (
                        stem if stem in {"client_master", "project_site_master"}
                        or stem.startswith("ecotech_") else f"ecotech_{stem}"
                    )
                    target = f"{target_stem}_silver"
                    for column in derived:
                        name = column["column_name"]
                        cursor.execute(
                            "SELECT 1 FROM information_schema.columns "
                            "WHERE table_schema=%s AND table_name=%s AND column_name=%s",
                            (silver_db, target, name),
                        )
                        if cursor.fetchone() is None:
                            mysql_type = shared.mysql_type(column["data_type"])
                            cursor.execute(
                                f"ALTER TABLE {shared.qualified(silver_db, target)} "
                                f"ADD COLUMN {shared.quote_identifier(name)} {mysql_type} NULL"
                            )
            for table, columns in _CONTEXT_TABLES.items():
                query = (
                    f"SELECT {','.join(shared.quote_identifier(name) for name in columns)} "
                    f"FROM {shared.qualified(bronze_db, table)}"
                )
                try:
                    cursor.execute(query)
                    tables[table] = cursor.fetchall()
                except pymysql.MySQLError as exc:
                    # --entity runs can operate where unrelated source tables
                    # have not been initialized; unavailable checks are warned.
                    if exc.args and exc.args[0] == 1146:
                        tables[table] = None
                    else:
                        raise
    finally:
        connection.close()

    def keyset(table, field):
        rows = tables.get(table)
        return None if rows is None else {_key(row.get(field)) for row in rows if row.get(field) is not None}

    work_rows = tables.get("ecotech_work_order_header_bronze")
    work_orders = None if work_rows is None else {
        _key(row.get("work_order_id")): row for row in work_rows if row.get("work_order_id") is not None
    }
    job_rows = tables.get("ecotech_service_execution_job_lines_bronze")
    chemical_rows = tables.get("ecotech_job_chemical_consumption_lines_bronze")
    lab_rows = tables.get("ecotech_lab_test_and_inspection_log_bronze")

    unneutralized_acid_jobs = _unneutralized_acid_jobs(chemical_rows, job_rows, work_orders)

    approved_lab_work_orders = None
    if lab_rows is not None:
        approved_lab_work_orders = {
            _key(row.get("work_order_id")) for row in lab_rows
            if row.get("work_order_id") is not None
            and "passed" in str(row.get("test_verdict") or "").casefold()
            and "approved" in str(row.get("test_verdict") or "").casefold()
        }

    return {
        "client_ids": keyset("client_master_bronze", "client_id"),
        "project_site_ids": keyset("project_site_master_bronze", "project_site_id"),
        "discipline_codes": keyset("ecotech_service_discipline_master_bronze", "discipline_code"),
        "standard_codes": keyset("ecotech_cleanliness_standard_master_bronze", "standard_code"),
        "item_ids": keyset("ecotech_chemical_and_pigging_catalog_bronze", "item_id"),
        "equipment_ids": keyset("ecotech_specialized_fleet_master_bronze", "equipment_id"),
        "project_ids": keyset("ecotech_turnaround_project_master_bronze", "project_id"),
        "work_orders": work_orders,
        "job_line_ids": None if job_rows is None else {
            _key(row.get("job_line_id")) for row in job_rows if row.get("job_line_id") is not None
        },
        "approved_lab_work_orders": approved_lab_work_orders,
        "unneutralized_acid_jobs": unneutralized_acid_jobs,
    }


def _key(value):
    return str(value).strip().upper() if value is not None else None


def _check_reference(value, collection_name, field, findings, rule="RULE_FOREIGN_KEY_NOT_FOUND"):
    if value in (None, ""):
        return
    context = VALIDATION_CONTEXT or {}
    collection = context.get(collection_name)
    if collection is None:
        findings.append(("RULE_FK_CHECK_UNAVAILABLE", "WARN",
                         f"could not verify {field}; Bronze reference data is unavailable"))
    elif _key(value) not in collection:
        findings.append((rule, "ERROR", f"{field} value {value!r} was not found in its parent entity"))


def _work_order(value):
    if VALIDATION_CONTEXT is None:
        return None
    return VALIDATION_CONTEXT.get("work_orders", {}).get(_key(value))


def _clean_numeric_id(value):
    """Expand scientific notation with Decimal, never binary float."""
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.upper() in {"NULL", "NONE", "NAN"}:
        return None
    if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)[eE][+-]?\d+", text):
        number = Decimal(text)
        text = format(number, "f")
        if "." in text:
            text = text.rstrip("0").rstrip(".")
    elif re.fullmatch(r"\d+\.0+", text):
        text = text.split(".", 1)[0]
    return text


def _parse_ecotech_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    for pattern in (
        "%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y/%m/%d",
        "%d/%m/%Y", "%m-%d-%Y", "%d-%b-%Y", "%d-%B-%Y",
    ):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            continue
    raise ValueError(f"unsupported Ecotech date format: {text!r}")


def _decimal_clean(value):
    text = re.sub(r"[^0-9.\-]", "", str(value))
    if not text or text in {"-", ".", "-."}:
        raise ValueError(f"invalid numeric/currency value: {value!r}")
    try:
        return Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"invalid numeric/currency value: {value!r}") from exc


def _as_boolean(value):
    normalized = str(value).strip().upper()
    if normalized in {"TRUE", "T", "YES", "Y", "1"}:
        return 1
    if normalized in {"FALSE", "F", "NO", "N", "0"}:
        return 0
    raise ValueError(f"invalid Boolean value: {value!r}")


def transform_value(value, data_type, field):
    if value is None or (isinstance(value, str) and not value.strip()):
        if field in BOOLEAN_FIELDS:
            raise ValueError("Boolean value is required")
        return None
    if field in BOOLEAN_FIELDS:
        return _as_boolean(value)
    if field in NUMERIC_ID_FIELDS:
        return _clean_numeric_id(value)
    if field in DATE_FIELDS:
        return _parse_ecotech_date(value)

    if isinstance(value, str):
        value = re.sub(r"\s+", " ", value.strip())
        if field in UPPER_FIELDS:
            value = value.upper()
        elif field in TITLE_FIELDS:
            value = value.title()
        if field == "rental_status":
            value = {
                "on job": "On Rental",
                "under maintenance": "Maintenance",
            }.get(value.casefold(), value)
        if field in _CANONICAL_TEXT:
            value = _CANONICAL_TEXT[field].get(value.casefold(), value)
    if field in CURRENCY_FIELDS:
        value = _decimal_clean(value)
    return shared.convert_value(value, data_type)


def conversion_failure(field, exc):
    if field in BOOLEAN_FIELDS:
        return "RULE_INVALID_BOOLEAN", "ERROR"
    if field in DATE_FIELDS or "date" in field.lower():
        return "RULE_INVALID_DATE", "ERROR"
    if field in NUMERIC_ID_FIELDS:
        return "RULE_INVALID_NUMERIC_ID", "ERROR"
    if field == "unit_of_measure":
        return "RULE_UNKNOWN_UOM", "ERROR"
    return "TYPE_CONVERSION", "ERROR"


def derive_values(values, filename):
    stem = filename.removesuffix(".csv")
    if stem == "client_master":
        match = re.search(r"\d+", str(values.get("payment_terms") or ""))
        return {"payment_terms_days": int(match.group()) if match else None}
    if stem == "project_site_master":
        numbers = re.findall(r"[-+]?\d+(?:\.\d+)?", str(values.get("gps_coordinates") or ""))
        if len(numbers) != 2:
            return {"latitude": None, "longitude": None}
        return {"latitude": Decimal(numbers[0]), "longitude": Decimal(numbers[1])}
    if stem == "ecotech_chemical_and_pigging_catalog":
        unit = str(values.get("unit_of_measure") or "").strip().casefold()
        uom = UOM_MAP.get(unit)
        cost, price = values.get("unit_cost_sar"), values.get("unit_price_sar")
        available, reorder_level = values.get("quantity_available"), values.get("reorder_level_qty")
        hazmat_text = str(values.get("un_hazmat_code") or "").strip().upper()
        is_hazmat = bool(re.search(r"\bUN\s*\d+\b", hazmat_text))
        return {
            "gross_unit_margin_sar": (price - cost) if price is not None and cost is not None else None,
            "needs_reorder": int(available <= reorder_level) if available is not None and reorder_level is not None else None,
            "is_hazmat_controlled": int(is_hazmat),
            "uom_code": uom[0] if uom else None,
            "pack_conversion_qty": uom[1] if uom else None,
            "base_unit_code": uom[2] if uom else None,
        }
    if stem == "ecotech_specialized_fleet_master":
        spec = str(values.get("power_rating_and_atex") or "")
        return {"is_atex_zone_certified": int(bool(re.search(r"ATEX|\bZone\b", spec, re.IGNORECASE)))}
    if stem == "ecotech_service_execution_job_lines":
        reynolds = values.get("reynolds_number_achieved")
        return {"is_turbulent_flow_achieved": int(reynolds is not None and reynolds >= 4000)}
    if stem == "ecotech_lab_test_and_inspection_log":
        verdict = str(values.get("test_verdict") or "").strip().casefold()
        return {"is_lab_test_passed": int(verdict == "passed & approved")}
    if stem == "ecotech_sales_invoice":
        subtotal = values.get("subtotal_amount_sar")
        actual_vat = values.get("vat_15_percent_sar")
        expected_vat = (subtotal * Decimal("0.15")).quantize(Decimal("0.01")) if subtotal is not None else None
        payment = str(values.get("payment_status") or "").strip().casefold()
        return {
            "expected_vat_15_sar": expected_vat,
            "vat_variance_sar": (actual_vat - expected_vat) if actual_vat is not None and expected_vat is not None else None,
            "is_paid": int(payment == "paid"),
        }
    if stem == "ecotech_work_order_header":
        area = str(values.get("plant_unit_area") or "")
        unit = re.search(r"\bunit\s*[- ]?\s*(\d+)\b", area, re.IGNORECASE)
        loop = re.search(r"\bloop\s*[- ]?\s*(\d+)\b", area, re.IGNORECASE)
        start, end = values.get("start_date"), values.get("end_date")
        duration = (end - start).days if isinstance(start, date) and isinstance(end, date) else None
        return {
            "plant_unit_code": f"UNIT-{unit.group(1)}" if unit else None,
            "loop_tag_ref": f"LOOP-{loop.group(1)}" if loop else None,
            "work_order_duration_days": duration,
        }
    return {}


def _nonnegative(values, fields, findings, rule):
    for field in fields:
        value = values.get(field)
        if value is not None and value < 0:
            findings.append((rule, "ERROR", f"{field} cannot be negative"))


def validate_row(values, filename):
    findings = []
    stem = filename.removesuffix(".csv")

    if stem == "client_master":
        cr_number = values.get("cr_number")
        if cr_number is not None and not re.fullmatch(r"[0-9]{10}", str(cr_number)):
            findings.append(("RULE_CR_FORMAT", "ERROR", "cr_number must contain exactly 10 digits"))
        _nonnegative(values, ("credit_limit_sar",), findings, "RULE_NEGATIVE_CREDIT_LIMIT")
        vat = values.get("vat_registration_number")
        if vat is not None and not re.fullmatch(r"3[0-9]{13}3", str(vat)):
            findings.append(("RULE_VAT_FORMAT_OR_EXCEL_TRUNCATION", "WARN",
                             "vat_registration_number does not match ^3[0-9]{13}3$; verify source precision"))

    elif stem == "project_site_master":
        _check_reference(values.get("client_id"), "client_ids", "client_id", findings)
        latitude, longitude = values.get("latitude"), values.get("longitude")
        if values.get("gps_coordinates") and (latitude is None or longitude is None):
            findings.append(("RULE_GPS_COORDINATES_FORMAT", "ERROR",
                             "gps_coordinates must contain latitude and longitude"))
        if latitude is not None and not Decimal("16.0") <= latitude <= Decimal("33.0"):
            findings.append(("RULE_GPS_LATITUDE_RANGE", "ERROR", "latitude must be between 16.0 and 33.0"))
        if longitude is not None and not Decimal("34.0") <= longitude <= Decimal("56.0"):
            findings.append(("RULE_GPS_LONGITUDE_RANGE", "ERROR", "longitude must be between 34.0 and 56.0"))

    elif stem == "ecotech_service_discipline_master":
        if not values.get("discipline_name"):
            findings.append(("RULE_DISCIPLINE_NAME_REQUIRED", "ERROR", "discipline_name is required"))

    elif stem == "ecotech_cleanliness_standard_master":
        for field in ("cleanliness_level", "equivalent_iso_4406"):
            if not values.get(field):
                findings.append(("RULE_STANDARD_VALUE_REQUIRED", "ERROR", f"{field} is required"))

    elif stem == "ecotech_chemical_and_pigging_catalog":
        if values.get("unit_of_measure") and not values.get("uom_code"):
            findings.append(("RULE_UNKNOWN_UOM", "ERROR",
                             f"unit_of_measure {values['unit_of_measure']!r} has no documented mapping"))
        cost, price = values.get("unit_cost_sar"), values.get("unit_price_sar")
        if cost is not None and price is not None and price < cost:
            findings.append(("RULE_NEGATIVE_GROSS_MARGIN", "ERROR", "unit_price_sar must be >= unit_cost_sar"))
        on_hand, allocated, available = (values.get(k) for k in
                                         ("quantity_on_hand", "quantity_allocated", "quantity_available"))
        if all(v is not None for v in (on_hand, allocated, available)):
            if on_hand < allocated:
                findings.append(("RULE_STOCK_ALLOCATION_EXCEEDS_ON_HAND", "ERROR",
                                 "quantity_on_hand must be >= quantity_allocated"))
            if (on_hand - allocated).quantize(Decimal("0.01")) != available.quantize(Decimal("0.01")):
                findings.append(("RULE_STOCK_AVAILABLE_RECON", "ERROR",
                                 "quantity_available must equal quantity_on_hand - quantity_allocated"))
        if "chemical" in str(values.get("item_category") or "").casefold() and not values.get("un_hazmat_code"):
            findings.append(("RULE_CHEMICAL_HAZMAT_CODE_REQUIRED", "ERROR",
                             "chemical catalog rows require un_hazmat_code"))
        hazmat_code = str(values.get("un_hazmat_code") or "").strip()
        if (hazmat_code and "chemical" in str(values.get("item_category") or "").casefold()
                and "non-haz" not in hazmat_code.casefold()
                and not re.search(r"\bUN\s*\d+\b", hazmat_code, re.IGNORECASE)):
            findings.append(("RULE_HAZMAT_CLASSIFICATION_INVALID", "ERROR",
                             "chemical un_hazmat_code must identify a UN classification or Non-Haz"))

    elif stem == "ecotech_specialized_fleet_master":
        _check_reference(values.get("discipline_code"), "discipline_codes", "discipline_code", findings)
        daily, monthly = values.get("daily_rate_sar"), values.get("monthly_rate_sar")
        if daily is not None and daily <= 0:
            findings.append(("RULE_DAILY_RATE_POSITIVE", "ERROR", "daily_rate_sar must be greater than zero"))
        if daily is not None and monthly is not None and monthly < daily:
            findings.append(("RULE_MONTHLY_RATE_MINIMUM", "ERROR", "monthly_rate_sar must be >= daily_rate_sar"))
        allowed = {"On Rental", "Available", "Maintenance"}
        if values.get("rental_status") and values["rental_status"] not in allowed:
            findings.append(("RULE_INVALID_RENTAL_STATUS", "ERROR",
                             f"rental_status must be one of {sorted(allowed)}"))

    elif stem == "ecotech_turnaround_project_master":
        year = values.get("execution_year")
        if year is not None and not 2007 <= year <= date.today().year + 2:
            findings.append(("RULE_EXECUTION_YEAR_RANGE", "ERROR",
                             f"execution_year must be between 2007 and {date.today().year + 2}"))

    elif stem == "ecotech_work_order_header":
        for field, collection in (
            ("client_id", "client_ids"),
            ("turnaround_project_id", "project_ids"),
            ("primary_discipline_code", "discipline_codes"),
            ("assigned_project_site_id", "project_site_ids"),
        ):
            _check_reference(values.get(field), collection, field, findings)
        start, end = values.get("start_date"), values.get("end_date")
        if start is not None and end is not None and end < start:
            findings.append(("ECOTECH_WORK_ORDER_DATE_ORDER", "ERROR", "end_date must be on or after start_date"))
        amount = values.get("total_contract_value_sar")
        if amount is not None and amount <= 0:
            findings.append(("RULE_CONTRACT_VALUE_POSITIVE", "ERROR", "total_contract_value_sar must be > 0"))
        if values.get("plant_unit_area") and (
            not values.get("plant_unit_code") or not values.get("loop_tag_ref")
        ):
            findings.append(("RULE_PLANT_UNIT_AREA_FORMAT", "WARN",
                             "plant_unit_area did not contain both a unit and loop identifier"))

    elif stem == "ecotech_service_execution_job_lines":
        work_order = _work_order(values.get("work_order_id"))
        _check_reference(values.get("work_order_id"), "work_orders", "work_order_id", findings)
        _check_reference(values.get("target_cleanliness_standard_code"), "standard_codes",
                         "target_cleanliness_standard_code", findings)
        _nonnegative(values, ("system_volume_liters", "reynolds_number_achieved"), findings,
                     "RULE_JOB_LINE_NEGATIVE")
        reynolds = values.get("reynolds_number_achieved")
        if (work_order and _key(work_order.get("primary_discipline_code")) == "DISC-OIL-HVOF"
                and reynolds is not None and reynolds < 4000):
            findings.append(("RULE_SUB_TURBULENT_OIL_FLUSH", "ERROR",
                             "DISC-OIL-HVOF requires reynolds_number_achieved >= 4000"))
        duration = values.get("flushing_duration_hours")
        if duration is not None and duration <= 0:
            findings.append(("RULE_FLUSHING_DURATION_POSITIVE", "ERROR",
                             "flushing_duration_hours must be greater than zero"))

    elif stem == "ecotech_job_chemical_consumption_lines":
        _check_reference(values.get("job_line_id"), "job_line_ids", "job_line_id", findings)
        _check_reference(values.get("item_id"), "item_ids", "item_id", findings)
        dosage = values.get("dosage_quantity_liters_or_kg")
        cost = values.get("unit_cost_sar")
        total = values.get("total_chemical_cost_sar")
        if dosage is not None and dosage <= 0:
            findings.append(("RULE_CHEMICAL_DOSAGE_POSITIVE", "ERROR",
                             "dosage_quantity_liters_or_kg must be greater than zero"))
        _nonnegative(values, ("dosage_quantity_liters_or_kg", "unit_cost_sar", "total_chemical_cost_sar"),
                     findings, "ECOTECH_CHEMICAL_NEGATIVE")
        if all(v is not None for v in (dosage, cost, total)):
            expected = (dosage * cost).quantize(Decimal("0.01"))
            if abs(expected - total) > Decimal("0.05"):
                findings.append(("RULE_CHEMICAL_COST_RECON", "ERROR",
                                 f"dosage * unit_cost ({expected}) differs from total_chemical_cost_sar ({total})"))
        line_is_acid = any("acid" in str(values.get(field) or "").casefold()
                           for field in ("chemical_name", "injection_stage"))
        job_key = _key(values.get("job_line_id"))
        acid_jobs = (VALIDATION_CONTEXT or {}).get("unneutralized_acid_jobs")
        if line_is_acid and acid_jobs is not None and job_key in acid_jobs:
            findings.append(("RULE_ACID_NEUTRALIZATION_STAGE_MISSING", "WARN",
                             "acid cleaning job has no passivation or neutralization stage"))

    elif stem == "ecotech_equipment_mobilization_note":
        for field, collection in (
            ("work_order_id", "work_orders"),
            ("client_id", "client_ids"),
            ("mobilized_equipment_id", "equipment_ids"),
        ):
            _check_reference(values.get(field), collection, field, findings)
        for field in ("site_entry_security_gate_pass", "hazmat_chemical_permit_no"):
            if not values.get(field):
                findings.append(("RULE_MOBILIZATION_PERMIT_REQUIRED", "ERROR", f"{field} is required"))

    elif stem == "ecotech_lab_test_and_inspection_log":
        _check_reference(values.get("work_order_id"), "work_orders", "work_order_id", findings)
        _check_reference(values.get("standard_code"), "standard_codes", "standard_code", findings)
        fields = ("particle_count_4um_per_ml", "particle_count_6um_per_ml",
                  "particle_count_14um_per_ml", "moisture_content_karl_fischer_ppm")
        _nonnegative(values, fields, findings, "ECOTECH_TEST_NEGATIVE")
        p4, p6, p14 = (values.get(f) for f in fields[:3])
        if all(v is not None for v in (p4, p6, p14)) and not (p4 >= p6 >= p14):
            findings.append(("RULE_INVALID_ISO4406_COUNT", "ERROR",
                             "particle counts must satisfy 4um >= 6um >= 14um >= 0"))
        if not values.get("inspector_badge_number"):
            findings.append(("RULE_INSPECTOR_BADGE_REQUIRED", "ERROR", "inspector_badge_number is required"))

    elif stem == "ecotech_sales_invoice":
        _check_reference(values.get("work_order_id"), "work_orders", "work_order_id", findings)
        _check_reference(values.get("client_id"), "client_ids", "client_id", findings)
        work_order_id = _key(values.get("work_order_id"))
        approved_work_orders = (VALIDATION_CONTEXT or {}).get("approved_lab_work_orders")
        if work_order_id and approved_work_orders is not None and work_order_id not in approved_work_orders:
            findings.append(("RULE_INVOICE_BEFORE_LAB_APPROVAL", "WARN",
                             "work order has no Passed & Approved lab test"))
        elif work_order_id and VALIDATION_CONTEXT is not None and approved_work_orders is None:
            findings.append(("RULE_LAB_APPROVAL_CHECK_UNAVAILABLE", "WARN",
                             "could not verify lab approval; Bronze lab data is unavailable"))
        if not values.get("invoice_number"):
            findings.append(("RULE_INVOICE_NUMBER_REQUIRED", "ERROR", "invoice_number is required"))
        subtotal = values.get("subtotal_amount_sar")
        vat = values.get("vat_15_percent_sar")
        total = values.get("total_invoice_amount_sar")
        if subtotal is not None and subtotal < 0:
            findings.append(("RULE_INVOICE_SUBTOTAL_NONNEGATIVE", "ERROR", "subtotal_amount_sar cannot be negative"))
        if subtotal is not None and vat is not None:
            expected_vat = (subtotal * Decimal("0.15")).quantize(Decimal("0.01"))
            if abs(vat - expected_vat) > Decimal("0.02"):
                findings.append(("RULE_INVOICE_VAT_RECON", "ERROR",
                                 f"VAT {vat} differs from 15% of subtotal ({expected_vat})"))
        if all(v is not None for v in (subtotal, vat, total)):
            expected_total = subtotal + vat
            if abs(total - expected_total) > Decimal("0.02"):
                findings.append(("ECOTECH_INVOICE_TOTAL_RECON", "ERROR",
                                 f"invoice total {total} differs from subtotal + VAT ({expected_total})"))
        qr = values.get("zatca_qr_uuid")
        if qr and not re.fullmatch(r"ZATCA-ECO-[0-9]{8}-[0-9]{4}", str(qr)):
            findings.append(("RULE_ZATCA_QR_FORMAT", "ERROR", "zatca_qr_uuid has an invalid Ecotech format"))

    return findings
