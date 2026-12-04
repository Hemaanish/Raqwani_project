"""Healthcare Medical Supplies Silver standardization and validation rules."""

import re
from datetime import date
from decimal import Decimal

from raqwani_etl.silver import shared

DIVISION_NAME = "Healthcare and Medical Supplies"
TARGET_PREFIX = "medical"
TRANSFORMATION_VERSION = "medical-silver-v5-healthcare-standardizations-with-cogs"
BRIDGE_SPECS = (
    {
        "source_table": "medical_category_master_silver",
        "source_key": "category_id",
        "source_column": "typical_clients",
        "target_table": "medical_category_client_type_silver",
        "target_column": "client_type",
    },
    {
        "source_table": "medical_ambulance_clinic_fleet_silver",
        "source_key": "unit_id",
        "source_column": "onboard_key_equipment",
        "target_table": "medical_fleet_unit_equipment_silver",
        "target_column": "equipment_name",
    },
    {
        "source_table": "medical_biomedical_service_log_silver",
        "source_key": "service_log_id",
        "source_column": "test_equipment_used",
        "target_table": "medical_service_test_equipment_silver",
        "target_column": "test_equipment_name",
    },
)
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

BOOLEAN_FIELDS = {"is_active"}
NUMERIC_ID_FIELDS = {"vat_registration_number", "cr_number"}
CURRENCY_FIELDS = {
    "credit_limit_sar", "standard_rate_sar", "unit_cost_sar", "unit_price_sar",
    "daily_rate_sar", "monthly_rate_sar", "total_contract_value_sar",
    "unit_rate_sar", "line_total_sar", "subtotal_amount_sar",
    "vat_15_percent_sar", "total_invoice_amount_sar",
}
TITLE_FIELDS = {
    "region", "nearest_city", "status", "category_name", "sfda_classification",
    "service_name", "compliance_standard", "crew_included", "contract_type",
    "contract_status", "line_type", "unit_type", "compliance_rating", "rental_status",
    "inspection_result", "biomedical_engineer_name", "driver_name", "device_name", "client_name",
    "handover_inspection_status", "payment_status",
}
UPPER_FIELDS = {"sfda_mdma_number", "model_or_sku", "batch_lot_number", "plate_or_serial_no"}

DERIVED_COLUMNS = {
    "client_master.csv": ({"table_name": "client_master.csv", "column_name": "payment_terms_days", "data_type": "INT", "is_nullable": "YES"},),
    "project_site_master.csv": (
        {"table_name": "project_site_master.csv", "column_name": "latitude", "data_type": "DECIMAL(10,6)", "is_nullable": "YES"},
        {"table_name": "project_site_master.csv", "column_name": "longitude", "data_type": "DECIMAL(10,6)", "is_nullable": "YES"},
    ),
    "medical_category_master.csv": ({"table_name": "medical_category_master.csv", "column_name": "is_high_risk_sfda", "data_type": "BOOLEAN", "is_nullable": "YES"},),
    "medical_service_catalog.csv": ({"table_name": "medical_service_catalog.csv", "column_name": "includes_paramedic_crew", "data_type": "BOOLEAN", "is_nullable": "YES"},),
    "medical_product_catalog.csv": (
        {"table_name": "medical_product_catalog.csv", "column_name": "temp_min_celsius", "data_type": "DECIMAL(5,2)", "is_nullable": "YES"},
        {"table_name": "medical_product_catalog.csv", "column_name": "temp_max_celsius", "data_type": "DECIMAL(5,2)", "is_nullable": "YES"},
        {"table_name": "medical_product_catalog.csv", "column_name": "is_cold_chain_required", "data_type": "BOOLEAN", "is_nullable": "YES"},
        {"table_name": "medical_product_catalog.csv", "column_name": "gross_unit_margin_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "YES"},
        {"table_name": "medical_product_catalog.csv", "column_name": "needs_reorder", "data_type": "BOOLEAN", "is_nullable": "YES"},
        {"table_name": "medical_product_catalog.csv", "column_name": "uom_code", "data_type": "VARCHAR(20)", "is_nullable": "YES"},
        {"table_name": "medical_product_catalog.csv", "column_name": "pack_conversion_qty", "data_type": "DECIMAL(14,2)", "is_nullable": "YES"},
        {"table_name": "medical_product_catalog.csv", "column_name": "base_unit_code", "data_type": "VARCHAR(20)", "is_nullable": "YES"},
    ),
    "medical_ambulance_clinic_fleet.csv": (
        {"table_name": "medical_ambulance_clinic_fleet.csv", "column_name": "is_jhah_certified", "data_type": "BOOLEAN", "is_nullable": "YES"},
        {"table_name": "medical_ambulance_clinic_fleet.csv", "column_name": "asset_age_years", "data_type": "INT", "is_nullable": "YES"},
    ),
    "medical_batch_inventory.csv": (
        {"table_name": "medical_batch_inventory.csv", "column_name": "days_to_expiry", "data_type": "INT", "is_nullable": "YES"},
        {"table_name": "medical_batch_inventory.csv", "column_name": "batch_fefo_status", "data_type": "VARCHAR(50)", "is_nullable": "YES"},
        {"table_name": "medical_batch_inventory.csv", "column_name": "is_batch_quarantined", "data_type": "BOOLEAN", "is_nullable": "YES"},
        {"table_name": "medical_batch_inventory.csv", "column_name": "temp_excursion_flag", "data_type": "BOOLEAN", "is_nullable": "YES"},
    ),
    "medical_contract_header.csv": ({"table_name": "medical_contract_header.csv", "column_name": "contract_duration_days", "data_type": "INT", "is_nullable": "YES"},),
    "medical_order_and_deployment_lines.csv": (
        {"table_name": "medical_order_and_deployment_lines.csv", "column_name": "medical_unit_id_fk", "data_type": "VARCHAR(255)", "is_nullable": "YES"},
        {"table_name": "medical_order_and_deployment_lines.csv", "column_name": "product_id_fk", "data_type": "VARCHAR(255)", "is_nullable": "YES"},
        {"table_name": "medical_order_and_deployment_lines.csv", "column_name": "estimated_cogs_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "YES"},
        {"table_name": "medical_order_and_deployment_lines.csv", "column_name": "gross_profit_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "YES"},
        {"table_name": "medical_order_and_deployment_lines.csv", "column_name": "uom_code", "data_type": "VARCHAR(20)", "is_nullable": "YES"},
        {"table_name": "medical_order_and_deployment_lines.csv", "column_name": "pack_conversion_qty", "data_type": "DECIMAL(14,2)", "is_nullable": "YES"},
        {"table_name": "medical_order_and_deployment_lines.csv", "column_name": "base_unit_code", "data_type": "VARCHAR(20)", "is_nullable": "YES"},
    ),
    "medical_biomedical_service_log.csv": (
        {"table_name": "medical_biomedical_service_log.csv", "column_name": "days_until_next_calibration", "data_type": "INT", "is_nullable": "YES"},
        {"table_name": "medical_biomedical_service_log.csv", "column_name": "is_calibration_sla_valid", "data_type": "BOOLEAN", "is_nullable": "YES"},
        {"table_name": "medical_biomedical_service_log.csv", "column_name": "biomedical_engineer_designation", "data_type": "VARCHAR(100)", "is_nullable": "YES"},
    ),
    "medical_dispatch_delivery_note.csv": (
        {"table_name": "medical_dispatch_delivery_note.csv", "column_name": "logged_transit_temp_celsius", "data_type": "DECIMAL(5,2)", "is_nullable": "YES"},
        {"table_name": "medical_dispatch_delivery_note.csv", "column_name": "temperature_datalogger_status", "data_type": "VARCHAR(255)", "is_nullable": "YES"},
        {"table_name": "medical_dispatch_delivery_note.csv", "column_name": "is_cold_chain_shipment", "data_type": "BOOLEAN", "is_nullable": "YES"},
        {"table_name": "medical_dispatch_delivery_note.csv", "column_name": "is_temp_compliant", "data_type": "BOOLEAN", "is_nullable": "YES"},
    ),
    "medical_sales_invoice.csv": (
        {"table_name": "medical_sales_invoice.csv", "column_name": "expected_vat_15_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "YES"},
        {"table_name": "medical_sales_invoice.csv", "column_name": "vat_variance_sar", "data_type": "DECIMAL(18,2)", "is_nullable": "YES"},
        {"table_name": "medical_sales_invoice.csv", "column_name": "is_paid", "data_type": "BOOLEAN", "is_nullable": "YES"},
    ),
}

COLUMN_TYPE_OVERRIDES = {
    "client_master.csv": {"is_active": "BOOLEAN"},
    "medical_ambulance_clinic_fleet.csv": {"daily_rate_sar": "DECIMAL(12,2)", "monthly_rate_sar": "DECIMAL(12,2)"},
    "medical_biomedical_service_log.csv": {"next_calibration_due": "DATE"},
    "medical_order_and_deployment_lines.csv": {"unit_rate_sar": "DECIMAL(14,2)", "line_total_sar": "DECIMAL(14,2)"},
}

DEDUP_ORDER_DIRECTION = "DESC"
ALLOW_CONFLICTING_DUPLICATE_FILES = {"medical_dispatch_delivery_note.csv"}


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
    if field == "temperature_datalogger_check":
        match = re.search(r"[-+]?\d+(?:\.\d+)?", str(value))
        if not match:
            raise ValueError(f"invalid temperature reading: {value!r}")
        return Decimal(match.group(0))
    if field == "storage_condition":
        return _storage_profile(value)[0]
    if isinstance(value, str):
        value = re.sub(r"\s+", " ", value.strip())
        if field == "biomedical_engineer_name":
            value = re.sub(r"^eng\.?\s*", "", value, flags=re.IGNORECASE)
        if field in UPPER_FIELDS:
            value = value.upper()
        elif field in TITLE_FIELDS:
            value = value.title()
        if field == "line_type":
            upper = value.upper()
            value = "Fleet Deployment" if "FLEET" in upper else "Medical Supply Order" if "MEDICAL" in upper or "SUPPLY" in upper else value
        if field == "client_ses_or_po_reference":
            value = value.replace(" ", "")
    if field in CURRENCY_FIELDS and isinstance(value, str):
        value = re.sub(r"[^0-9.-]", "", value)
    return shared.convert_value(value, data_type)


def conversion_failure(field, exc):
    if field in BOOLEAN_FIELDS:
        return "RULE_INVALID_BOOLEAN", "ERROR"
    if "date" in field.lower() or "due" in field.lower():
        return "RULE_INVALID_DATE", "ERROR"
    return "TYPE_CONVERSION", "ERROR"


def _decimal(values, field):
    value = values.get(field)
    return Decimal(str(value)) if value is not None else None


def _temperature_range(text):
    # Treat the hyphen between two range values as a separator, while still
    # preserving explicit negative temperatures such as "-20 to -10 C".
    numbers = re.findall(r"(?<![\d.])[-+]?\d+(?:\.\d+)?", str(text or ""))
    return (Decimal(numbers[0]), Decimal(numbers[1])) if len(numbers) >= 2 else (None, None)


def _storage_profile(value):
    """Map source storage text to an approved code and temperature range."""
    text = re.sub(r"\s+", " ", str(value or "").strip()).casefold()
    explicit = _temperature_range(text)
    base = re.sub(r"\s*\([^)]*\)", "", text).strip()
    standardized = {
        "ambient": ("AMBIENT", Decimal("15.00"), Decimal("25.00")),
        "controlled_ambient": ("CONTROLLED_AMBIENT", Decimal("15.00"), Decimal("25.00")),
        "dry_ambient": ("DRY_AMBIENT", Decimal("15.00"), Decimal("25.00")),
        "dry_cool": ("DRY_COOL", Decimal("10.00"), Decimal("25.00")),
        "dry_sterile": ("DRY_STERILE", Decimal("15.00"), Decimal("25.00")),
        "dry_wide": ("DRY_WIDE", Decimal("2.00"), Decimal("30.00")),
        "well_ventilated": ("WELL_VENTILATED", Decimal("15.00"), Decimal("25.00")),
    }
    if base in standardized:
        return standardized[base]
    if base == "ambient":
        return "AMBIENT", Decimal("15.00"), Decimal("25.00")
    if base == "controlled":
        return "CONTROLLED_AMBIENT", Decimal("15.00"), Decimal("25.00")
    if base == "dry ambient":
        return "DRY_AMBIENT", Decimal("15.00"), Decimal("25.00")
    if base in {"dry cool", "cool dry"}:
        minimum, maximum = explicit if explicit != (None, None) else (Decimal("10.00"), Decimal("25.00"))
        return "DRY_COOL", minimum, maximum
    if base == "dry sterile":
        return "DRY_STERILE", Decimal("15.00"), Decimal("25.00")
    if base == "dry":
        minimum, maximum = explicit if explicit != (None, None) else (Decimal("2.00"), Decimal("30.00"))
        return "DRY_WIDE", minimum, maximum
    if base == "well ventilated":
        return "WELL_VENTILATED", Decimal("15.00"), Decimal("25.00")
    return str(value).strip(), explicit[0], explicit[1]


def _standardize_uom(value):
    text = re.sub(r"\s+", " ", str(value or "").strip())
    normalized = text.casefold()
    match = re.fullmatch(r"(box|pack)\s*/\s*(\d+(?:\.\d+)?)", normalized)
    if match:
        code = "BOX" if match.group(1) == "box" else "PK"
        return code, Decimal(match.group(2)), "EA"
    fixed = {
        "piece": ("EA", Decimal("1"), "EA"),
        "unit": ("EA", Decimal("1"), "EA"),
        "cylinder": ("CYL", Decimal("1"), "CYL"),
        "kit": ("KIT", Decimal("1"), "KIT"),
        "pack": ("PK", Decimal("1"), "PK"),
        "roll": ("RL", Decimal("1"), "RL"),
        "set": ("SET", Decimal("1"), "SET"),
        "station": ("STN", Decimal("1"), "STN"),
        "months": ("MON", Decimal("1"), "MON"),
    }
    return fixed.get(normalized, (None, None, None))


def derive_raw_values(raw, filename):
    if filename == "medical_dispatch_delivery_note.csv":
        value = raw.get("temperature_datalogger_check")
        return {"temperature_datalogger_status": re.sub(r"\s+", " ", str(value).strip()) if value is not None else None}
    if filename == "medical_biomedical_service_log.csv":
        engineer = str(raw.get("biomedical_engineer_name") or "")
        designation = "Engineer" if re.match(r"^\s*eng\.?\b", engineer, re.IGNORECASE) else None
        return {"biomedical_engineer_designation": designation}
    return {}


def derive_values(values, filename):
    stem = filename.removesuffix(".csv")
    if stem == "client_master":
        match = re.search(r"(\d+)", str(values.get("payment_terms", "")))
        return {"payment_terms_days": int(match.group(1)) if match else None}
    if stem == "project_site_master":
        parts = [part.strip() for part in str(values.get("gps_coordinates") or "").split(",")]
        return {"latitude": Decimal(parts[0]) if len(parts) == 2 and parts[0] else None, "longitude": Decimal(parts[1]) if len(parts) == 2 and parts[1] else None}
    if stem == "medical_category_master":
        return {"is_high_risk_sfda": 1 if "class iii" in str(values.get("sfda_classification", "")).lower() else 0}
    if stem == "medical_service_catalog":
        return {"includes_paramedic_crew": 1 if str(values.get("crew_included") or "").strip() else 0}
    if stem == "medical_product_catalog":
        _, minimum, maximum = _storage_profile(values.get("storage_condition"))
        cost, price = _decimal(values, "unit_cost_sar"), _decimal(values, "unit_price_sar")
        on_hand, reorder = _decimal(values, "quantity_on_hand"), _decimal(values, "reorder_level_qty")
        uom_code, pack_qty, base_unit = _standardize_uom(values.get("unit_of_measure"))
        return {"temp_min_celsius": minimum, "temp_max_celsius": maximum, "is_cold_chain_required": 1 if minimum is not None and minimum < 15 else 0, "gross_unit_margin_sar": price - cost if price is not None and cost is not None else None, "needs_reorder": 1 if on_hand is not None and reorder is not None and on_hand <= reorder else 0, "uom_code": uom_code, "pack_conversion_qty": pack_qty, "base_unit_code": base_unit}
    if stem == "medical_ambulance_clinic_fleet":
        text = str(values.get("compliance_rating") or "").lower()
        try:
            age = date.today().year - int(str(values.get("year_commissioned")))
        except (TypeError, ValueError):
            age = None
        return {"is_jhah_certified": 1 if "jhah" in text else 0, "asset_age_years": age}
    if stem == "medical_batch_inventory":
        expiry = values.get("expiry_date")
        days = (expiry - date.today()).days if expiry else None
        status = "EXPIRED" if days is not None and days < 0 else "CRITICAL_NEAR_EXPIRY" if days is not None and days <= 90 else "MONITOR_6M" if days is not None and days <= 180 else "ACTIVE_SAFE" if days is not None else None
        release = str(values.get("sfda_release_status") or "").lower()
        temp = str(values.get("storage_temp_verified_celsius") or "")
        return {"days_to_expiry": days, "batch_fefo_status": status, "is_batch_quarantined": 1 if any(word in release for word in ("quarantine", "hold", "reject")) else 0, "temp_excursion_flag": 1 if not re.search(r"[-+]?\d+(?:\.\d+)?", temp) else 0}
    if stem == "medical_contract_header":
        start, end = values.get("start_date"), values.get("end_date")
        return {"contract_duration_days": (end - start).days if start and end else None}
    if stem == "medical_order_and_deployment_lines":
        line_type, reference = values.get("line_type"), values.get("reference_id")
        quantity, rate, total = (_decimal(values, field) for field in ("quantity_or_duration", "unit_rate_sar", "line_total_sar"))
        uom_code, pack_qty, base_unit = _standardize_uom(values.get("unit_of_measure"))
        return {"medical_unit_id_fk": reference if line_type == "Fleet Deployment" else None, "product_id_fk": reference if line_type == "Medical Supply Order" else None, "estimated_cogs_sar": None, "gross_profit_sar": None, "uom_code": uom_code, "pack_conversion_qty": pack_qty, "base_unit_code": base_unit}
    if stem == "medical_biomedical_service_log":
        due = values.get("next_calibration_due")
        return {"days_until_next_calibration": (due - date.today()).days if due else None, "is_calibration_sla_valid": 1 if due and due >= date.today() else 0}
    if stem == "medical_dispatch_delivery_note":
        text = str(values.get("temperature_datalogger_status") or values.get("temperature_datalogger_check") or "")
        match = re.search(r"[-+]?\d+(?:\.\d+)?", text)
        temperature = Decimal(match.group(0)) if match else None
        return {"logged_transit_temp_celsius": temperature, "is_cold_chain_shipment": 1 if temperature is not None and temperature < 15 else 0, "is_temp_compliant": 1 if temperature is not None and 15 <= temperature <= 25 else 0}
    if stem == "medical_sales_invoice":
        subtotal, vat = _decimal(values, "subtotal_amount_sar"), _decimal(values, "vat_15_percent_sar")
        expected = (subtotal * Decimal("0.15")).quantize(Decimal("0.01")) if subtotal is not None else None
        return {"expected_vat_15_sar": expected, "vat_variance_sar": vat - expected if vat is not None and expected is not None else None, "is_paid": 1 if values.get("payment_status") == "Paid" else 0}
    return {}


def post_load(connection, silver_db, logger):
    """Calculate product-order COGS after the product Silver table is available."""
    orders = shared.qualified(silver_db, "medical_order_and_deployment_lines_silver")
    products = shared.qualified(silver_db, "medical_product_catalog_silver")
    with connection.cursor() as cursor:
        cursor.execute(
            f"UPDATE {orders} AS o "
            f"JOIN {products} AS p ON p.product_id=o.product_id_fk "
            "SET o.estimated_cogs_sar=ROUND(o.quantity_or_duration "
            "* COALESCE(o.pack_conversion_qty,p.pack_conversion_qty,1) "
            "* p.unit_cost_sar,2), "
            "o.gross_profit_sar=o.line_total_sar-ROUND(o.quantity_or_duration "
            "* COALESCE(o.pack_conversion_qty,p.pack_conversion_qty,1) "
            "* p.unit_cost_sar,2) "
            "WHERE o.product_id_fk IS NOT NULL AND p.unit_cost_sar IS NOT NULL"
        )
        updated = cursor.rowcount
    connection.commit()
    logger.info("Healthcare product-order enrichment updated %d rows", updated)


def validate_row(values, filename):
    findings = []
    stem = filename.removesuffix(".csv")

    def nonnegative(fields, rule):
        for field in fields:
            if values.get(field) is not None and values[field] < 0:
                findings.append((rule, "ERROR", f"{field} cannot be negative"))

    if stem == "client_master":
        if values.get("cr_number") and not re.fullmatch(r"[0-9]{10}", values["cr_number"]):
            findings.append(("RULE_CR_FORMAT", "ERROR", "cr_number must contain 10 digits"))
        vat = values.get("vat_registration_number")
        if vat and not re.fullmatch(r"3[0-9]{13}3", vat):
            severity = "WARN" if re.fullmatch(r"3[0-9]{14}", vat) else "ERROR"
            findings.append(("RULE_VAT_TRUNCATED_BY_EXCEL" if severity == "WARN" else "RULE_VAT_FORMAT", severity, "invalid VAT registration number"))
        nonnegative(("credit_limit_sar",), "RULE_NEGATIVE_AMOUNT")
    elif stem == "project_site_master":
        latitude, longitude = values.get("latitude"), values.get("longitude")
        if latitude is not None and not Decimal("16") <= latitude <= Decimal("33"):
            findings.append(("RULE_GPS_BOUNDS", "ERROR", "latitude is outside KSA bounds"))
        if longitude is not None and not Decimal("34") <= longitude <= Decimal("56"):
            findings.append(("RULE_GPS_BOUNDS", "ERROR", "longitude is outside KSA bounds"))
    elif stem == "medical_category_master":
        if not values.get("category_name") or not values.get("sfda_classification"):
            findings.append(("RULE_CATEGORY_REQUIRED", "ERROR", "category_name and sfda_classification are required"))
    elif stem == "medical_service_catalog":
        if values.get("standard_rate_sar") is not None and values["standard_rate_sar"] <= 0:
            findings.append(("RULE_SERVICE_RATE_POSITIVE", "ERROR", "standard_rate_sar must be greater than zero"))
    elif stem == "medical_product_catalog":
        cost, price = values.get("unit_cost_sar"), values.get("unit_price_sar")
        if cost is not None and price is not None and price < cost:
            findings.append(("RULE_PRODUCT_MARGIN", "ERROR", "unit_price_sar cannot be below unit_cost_sar"))
        on_hand, allocated, available = (values.get(field) for field in ("quantity_on_hand", "quantity_allocated", "quantity_available"))
        # On-hand and allocated quantities cannot be negative.  Available stock,
        # however, may be negative when reservations/orders exceed current stock;
        # that is a valid backorder/shortage state and must not remove the product
        # from Silver because downstream order lines still need the product key.
        if any(value is not None and value < 0 for value in (on_hand, allocated)):
            findings.append(("RULE_PRODUCT_QUANTITY_NEGATIVE", "ERROR", "quantity_on_hand and quantity_allocated cannot be negative"))
        if None not in (on_hand, allocated) and allocated > on_hand:
            findings.append(("RULE_PRODUCT_ALLOCATION_WARNING", "WARN", "quantity_allocated exceeds quantity_on_hand; product is in shortage/backorder state"))
        if None not in (on_hand, allocated, available) and on_hand - allocated != available:
            findings.append(("RULE_PRODUCT_BALANCE", "ERROR", "quantity_on_hand minus allocated differs from available"))
    elif stem == "medical_ambulance_clinic_fleet":
        daily, monthly = values.get("daily_rate_sar"), values.get("monthly_rate_sar")
        if daily is not None and daily <= 0:
            findings.append(("RULE_FLEET_DAILY_RATE_POSITIVE", "ERROR", "daily_rate_sar must be greater than zero"))
        if daily is not None and monthly is not None and monthly < daily:
            findings.append(("RULE_FLEET_RATE_ORDER", "ERROR", "monthly_rate_sar is below daily_rate_sar"))
        if values.get("rental_status") not in {"On Rental", "Available", "Maintenance", None}:
            findings.append(("RULE_FLEET_STATUS", "ERROR", "invalid rental_status"))
    elif stem == "medical_batch_inventory":
        manufactured, expiry = values.get("manufacture_date"), values.get("expiry_date")
        if manufactured and expiry and expiry <= manufactured:
            findings.append(("RULE_INVALID_BATCH_DATES", "ERROR", "expiry_date must be after manufacture_date"))
        nonnegative(("batch_quantity",), "RULE_BATCH_NEGATIVE_QTY")
    elif stem == "medical_contract_header":
        start, end = values.get("start_date"), values.get("end_date")
        if start and end and end < start:
            findings.append(("RULE_CONTRACT_DATE_ORDER", "ERROR", "end_date is before start_date"))
        if values.get("total_contract_value_sar") is not None and values["total_contract_value_sar"] <= 0:
            findings.append(("RULE_CONTRACT_VALUE_POSITIVE", "ERROR", "total_contract_value_sar must be greater than zero"))
    elif stem == "medical_order_and_deployment_lines":
        if values.get("line_type") not in {"Fleet Deployment", "Medical Supply Order", None}:
            findings.append(("RULE_LINE_TYPE", "ERROR", "invalid line_type"))
        nonnegative(("quantity_or_duration", "unit_rate_sar", "line_total_sar"), "RULE_ORDER_LINE_NEGATIVE")
        if values.get("quantity_or_duration") is not None and values["quantity_or_duration"] <= 0:
            findings.append(("RULE_ORDER_QUANTITY_POSITIVE", "ERROR", "quantity_or_duration must be greater than zero"))
        if values.get("unit_rate_sar") is not None and values["unit_rate_sar"] <= 0:
            findings.append(("RULE_ORDER_RATE_POSITIVE", "ERROR", "unit_rate_sar must be greater than zero"))
        quantity, rate, total = values.get("quantity_or_duration"), values.get("unit_rate_sar"), values.get("line_total_sar")
        if all(value is not None for value in (quantity, rate, total)) and abs(quantity * rate - total) > Decimal("0.05"):
            findings.append(("RULE_ORDER_LINE_RECON", "ERROR", "quantity times unit rate differs from line total"))
    elif stem == "medical_biomedical_service_log":
        calibrated, due = values.get("calibration_date"), values.get("next_calibration_due")
        if calibrated and due and due <= calibrated:
            findings.append(("RULE_CALIBRATION_DATE_ORDER", "ERROR", "next_calibration_due must be after calibration_date"))
    elif stem == "medical_sales_invoice":
        nonnegative(("subtotal_amount_sar", "vat_15_percent_sar", "total_invoice_amount_sar"), "RULE_INVOICE_AMOUNT_NEGATIVE")
        subtotal, vat, total = (values.get(field) for field in ("subtotal_amount_sar", "vat_15_percent_sar", "total_invoice_amount_sar"))
        if all(value is not None for value in (subtotal, vat)) and abs(vat - (subtotal * Decimal("0.15")).quantize(Decimal("0.01"))) > Decimal("0.02"):
            findings.append(("RULE_INVOICE_VAT_RECON", "ERROR", "VAT differs from 15 percent of subtotal"))
        if all(value is not None for value in (subtotal, vat, total)) and abs(total - subtotal - vat) > Decimal("0.02"):
            findings.append(("RULE_INVOICE_TOTAL_RECON", "ERROR", "total differs from subtotal plus VAT"))
        if values.get("zatca_qr_uuid") and not re.fullmatch(r"ZATCA-MED-[0-9]{8}-[0-9]{4}", values["zatca_qr_uuid"]):
            findings.append(("RULE_ZATCA_QR_FORMAT", "ERROR", "invalid zatca_qr_uuid format"))
        if values.get("payment_status") not in {"Paid", "Pending", "Overdue", None}:
            findings.append(("RULE_PAYMENT_STATUS", "ERROR", "invalid payment_status"))
    return findings
