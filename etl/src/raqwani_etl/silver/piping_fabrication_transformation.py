"""Piping and Fabrication Silver transformations and validations."""

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import re

from raqwani_etl.silver import common as shared

DIVISION_NAME = "Piping and Fabrication"
TARGET_PREFIX = "fabrication"
TRANSFORMATION_VERSION = "fabrication-silver-v6-pasted-rules"
LOAD_ORDER = (
    "client_master.csv", "fabrication_category_master.csv", "piping_metallurgy_master.csv",
    "welding_procedure_wps_master.csv", "fabrication_facility_master.csv",
    "project_site_master.csv", "piping_product_catalog.csv",
    "fabrication_job_order_header.csv", "pipe_spool_tracking_lines.csv",
    "pipe_spool_bom_component_lines.csv", "spool_qa_inspection_log.csv",
    "fabrication_delivery_note.csv", "fabrication_sales_invoice.csv",
)
KEY_OVERRIDES = {
    "fabrication_category_master.csv": ("dimension_id",),
    "pipe_spool_bom_component_lines.csv": ("bom_line_id",),
    "welding_procedure_wps_master.csv": ("wps_id",),
    "piping_product_catalog.csv": ("item_sku",),
    "spool_qa_inspection_log.csv": ("inspection_id",),
}

# Silver types are overridden here so the runner creates/updates targets to
# match the normalized values. Metadata columns are deliberately untouched.
COLUMN_TYPE_OVERRIDES = {
    "client_master.csv": {
        "cr_number": "VARCHAR(20)", "vat_registration_number": "VARCHAR(15)",
        "credit_limit_sar": "DECIMAL(18,2)", "is_active": "BOOLEAN",
    },
    "fabrication_category_master.csv": {"dimension_id": "VARCHAR(50)"},
    "piping_metallurgy_master.csv": {"service_temperature_range": "VARCHAR(100)", "corrosion_allowance_mm": "DECIMAL(5,2)"},
    "welding_procedure_wps_master.csv": {
        "diameter_range_qualified_inch": "VARCHAR(100)", "preheat_temperature_c": "DECIMAL(5,2)",
        "aramco_approval_code": "VARCHAR(100)",
    },
    "fabrication_facility_master.csv": {
        "covered_shop_area_sqm": "DECIMAL(14,2)", "open_laydown_yard_sqm": "DECIMAL(14,2)",
        "monthly_spool_capacity_dia_inch": "DECIMAL(14,2)", "overhead_crane_capacity_tons": "DECIMAL(10,2)",
        "certified_welding_bays": "INT", "hydrostatic_test_bays": "INT", "aramco_approved_shop": "BOOLEAN",
    },
    "piping_product_catalog.csv": {
        "quantity_on_hand": "DECIMAL(14,2)", "quantity_allocated": "DECIMAL(14,2)", "quantity_available": "DECIMAL(14,2)",
        "quantity_sold_ytd": "DECIMAL(14,2)", "reorder_level_qty": "DECIMAL(14,2)",
    },
    "fabrication_job_order_header.csv": {"contract_value_sar": "DECIMAL(18,2)"},
    "pipe_spool_bom_component_lines.csv": {
        "component_quantity": "DECIMAL(12,2)", "unit_cost_sar": "DECIMAL(18,2)", "extended_cost_sar": "DECIMAL(18,2)",
    },
    "pipe_spool_tracking_lines.csv": {
        "nominal_pipe_size": "VARCHAR(100)", "isometric_drawing_number": "VARCHAR(255)",
        "total_weld_joints": "INT", "hydrostatic_test_pressure_bar": "DECIMAL(10,2)",
    },
    "spool_qa_inspection_log.csv": {
        "client_tpi_signoff": "BOOLEAN", "inspector_certification_badge": "VARCHAR(255)",
    },
    "fabrication_sales_invoice.csv": {
        "subtotal_amount_sar": "DECIMAL(18,2)", "vat_15_percent_sar": "DECIMAL(18,2)",
        "total_invoice_amount_sar": "DECIMAL(18,2)", "client_ses_or_po_reference": "VARCHAR(50)",
    },
}
SUPPLEMENTAL_COLUMNS = {
    "client_master.csv": (
        {"table_name": "client_master.csv", "column_name": "payment_terms_days", "data_type": "INT", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
    ),
    "project_site_master.csv": (
        {"table_name": "project_site_master.csv", "column_name": "latitude", "data_type": "DECIMAL(9,6)", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
        {"table_name": "project_site_master.csv", "column_name": "longitude", "data_type": "DECIMAL(9,6)", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
    ),
    "welding_procedure_wps_master.csv": (
        {"table_name": "welding_procedure_wps_master.csv", "column_name": "is_pwht_applicable", "data_type": "BOOLEAN", "key_type": "ATTRIBUTE", "is_nullable": "NO"},
    ),
    "piping_product_catalog.csv": (
        {"table_name": "piping_product_catalog.csv", "column_name": "gross_unit_margin_sar", "data_type": "DECIMAL(18,2)", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
        {"table_name": "piping_product_catalog.csv", "column_name": "needs_reorder", "data_type": "BOOLEAN", "key_type": "ATTRIBUTE", "is_nullable": "NO"},
        {"table_name": "piping_product_catalog.csv", "column_name": "nps_primary_inches", "data_type": "DECIMAL(8,3)", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
        {"table_name": "piping_product_catalog.csv", "column_name": "nps_branch_inches", "data_type": "DECIMAL(8,3)", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
    ),
    "fabrication_job_order_header.csv": (
        {"table_name": "fabrication_job_order_header.csv", "column_name": "planned_duration_days", "data_type": "INT", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
        {"table_name": "fabrication_job_order_header.csv", "column_name": "rate_per_dia_inch_sar", "data_type": "DECIMAL(18,2)", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
    ),
    "pipe_spool_tracking_lines.csv": (
        {"table_name": "pipe_spool_tracking_lines.csv", "column_name": "fabrication_cycle_days", "data_type": "INT", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
        {"table_name": "pipe_spool_tracking_lines.csv", "column_name": "nps_primary_inches", "data_type": "DECIMAL(8,3)", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
        {"table_name": "pipe_spool_tracking_lines.csv", "column_name": "nps_branch_inches", "data_type": "DECIMAL(8,3)", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
    ),
    "spool_qa_inspection_log.csv": (
        {"table_name": "spool_qa_inspection_log.csv", "column_name": "is_qa_passed", "data_type": "BOOLEAN", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
        {"table_name": "spool_qa_inspection_log.csv", "column_name": "inspection_id", "data_type": "VARCHAR(50)", "key_type": "PRIMARY KEY", "is_nullable": "NO", "position": "1"},
    ),
    "fabrication_sales_invoice.csv": (
        {"table_name": "fabrication_sales_invoice.csv", "column_name": "expected_vat_15_sar", "data_type": "DECIMAL(18,2)", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
        {"table_name": "fabrication_sales_invoice.csv", "column_name": "vat_variance_sar", "data_type": "DECIMAL(18,2)", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
        {"table_name": "fabrication_sales_invoice.csv", "column_name": "is_paid", "data_type": "BOOLEAN", "key_type": "ATTRIBUTE", "is_nullable": "YES"},
    ),
}

DERIVED_COLUMNS = {
    "client_master.csv": ("payment_terms_days",),
    "project_site_master.csv": ("latitude", "longitude"),
    "welding_procedure_wps_master.csv": ("is_pwht_applicable",),
    "piping_product_catalog.csv": ("gross_unit_margin_sar", "needs_reorder", "nps_primary_inches", "nps_branch_inches"),
    "fabrication_job_order_header.csv": ("planned_duration_days", "rate_per_dia_inch_sar"),
    "pipe_spool_tracking_lines.csv": ("fabrication_cycle_days", "nps_primary_inches", "nps_branch_inches"),
    "spool_qa_inspection_log.csv": ("is_qa_passed",),
    "fabrication_sales_invoice.csv": ("expected_vat_15_sar", "vat_variance_sar", "is_paid"),
}

UNIQUE_COLUMNS = {"fabrication_sales_invoice.csv": ("invoice_number",)}

REFERENCE_SPECS = {
    "project_site_master.csv": {"client_ids": ("client_master_silver", "client_id")},
    "piping_product_catalog.csv": {"dimension_ids": ("fabrication_category_master_silver", "dimension_id")},
    "fabrication_job_order_header.csv": {
        "client_ids": ("client_master_silver", "client_id"),
        "project_site_ids": ("project_site_master_silver", "project_site_id"),
        "materials": ("fabrication_piping_metallurgy_master_silver", "material_code", "material_family"),
        "wps": ("fabrication_welding_procedure_wps_master_silver", "wps_id", "base_material_p_number"),
        "facility_ids": ("fabrication_facility_master_silver", "facility_id"),
    },
    "pipe_spool_tracking_lines.csv": {
        "jobs": ("fabrication_job_order_header_silver", "job_order_id"),
        "materials": ("fabrication_piping_metallurgy_master_silver", "material_code", "material_family"),
    },
    "pipe_spool_bom_component_lines.csv": {
        "spools": ("fabrication_pipe_spool_tracking_lines_silver", "spool_id", "material_code"),
        "products": ("fabrication_piping_product_catalog_silver", "item_sku", "material_grade"),
    },
    "spool_qa_inspection_log.csv": {
        "spools": ("fabrication_pipe_spool_tracking_lines_silver", "spool_id"),
        "jobs": ("fabrication_job_order_header_silver", "job_order_id"),
    },
    "fabrication_delivery_note.csv": {
        "jobs": ("fabrication_job_order_header_silver", "job_order_id"),
        "client_ids": ("client_master_silver", "client_id"),
        "project_site_ids": ("project_site_master_silver", "project_site_id"),
        "facility_ids": ("fabrication_facility_master_silver", "facility_id"),
    },
    "fabrication_sales_invoice.csv": {
        "jobs": ("fabrication_job_order_header_silver", "job_order_id", "total_diameter_inches"),
        "client_ids": ("client_master_silver", "client_id"),
        "project_site_ids": ("project_site_master_silver", "project_site_id"),
    },
}

BOOL_FIELDS = {
    ("client_master", "is_active"),
    ("fabrication_facility_master", "aramco_approved_shop"),
    ("spool_qa_inspection_log", "client_tpi_signoff"),
}
TRUE_VALUES = {"true", "t", "yes", "y", "1"}
FALSE_VALUES = {"false", "f", "no", "n", "0"}


def _clean_text(value):
    return value.strip() if isinstance(value, str) else value


def _decimal_text(value):
    text = re.sub(r"[^0-9.\-]", "", str(value))
    if not text or text in {"-", ".", "-."}:
        raise ValueError(f"invalid numeric value: {value!r}")
    return Decimal(text)


def _title(value):
    text = _clean_text(value)
    if not isinstance(text, str) or not text:
        return text
    canonical = {"delivered": "Delivered", "in transit": "In transit", "in progress": "In progress",
                 "completed": "Completed", "paid": "Paid", "pending": "Pending", "overdue": "Overdue",
                 "pass": "Pass", "fail": "Fail", "re-weld required": "Re-Weld Required",
                 "fabricated & accepted": "Fabricated & Accepted", "in fit-up": "In Fit-Up"}
    return canonical.get(text.casefold(), text[:1].upper() + text[1:].lower())


def _canonical_client(value):
    text = re.sub(r"\s+", " ", str(value)).strip()
    aliases = {
        "arabian drilling company (adc)": "Arabian Drilling Company (ADC)",
        "dps (drilling & petroleum services company)": "DPS (Drilling & Petroleum Services Company)",
        "enppi (engineering for petroleum & process industries)": "ENPPI (Engineering for Petroleum & Process Industries)",
        "expro group": "EXPRO Group", "halliburton": "Halliburton",
        "hyundai engineering co., ltd.": "Hyundai Engineering Co., Ltd.",
        "jana marine services co. llc": "Jana Marine Services Co. LLC",
        "kca deutag drilling": "KCA DEUTAG Drilling",
        "kingdom of saudi arabia (government entities)": "Kingdom of Saudi Arabia (Government Entities)",
        "larsen & toubro (l&t)": "Larsen & Toubro (L&T)",
        "ma'aden (saudi arabian mining company)": "MA'ADEN (Saudi Arabian Mining Company)",
        "marafiq (power & water utility co. for jubail and yanbu)": "MARAFIQ (Power & Water Utility Co. for Jubail and Yanbu)",
        "npcc (national petroleum construction company)": "NPCC (National Petroleum Construction Company)",
        "sabic (saudi basic industries corporation)": "SABIC (Saudi Basic Industries Corporation)",
        "saipem": "Saipem", "sanad (saudi aramco nabors drilling)": "SANAD (Saudi Aramco Nabors Drilling)",
        "satorp (saudi aramco total refining & petrochemicals)": "SATORP (Saudi Aramco Total Refining & Petrochemicals)",
        "saudi aramco": "Saudi Aramco", "saudi electricity company (sec)": "Saudi Electricity Company (SEC)",
        "slb (schlumberger)": "SLB (Schlumberger)",
        "sipchem (sahara international petrochemical co.)": "Sipchem (Sahara International Petrochemical Co.)",
        "taqa (industrialization & energy services co.)": "TAQA (Industrialization & Energy Services Co.)",
        "weatherford": "Weatherford",
        "yasref (yanbu aramco sinopec refining company)": "YASREF (Yanbu Aramco Sinopec Refining Company)",
        "baker hughes": "Baker Hughes",
    }
    return aliases.get(text.casefold(), text)


def _canonical_person(value):
    text = re.sub(r"\s+", " ", str(value)).strip()
    # Normalize capitalization and hyphenated surnames; do not merge distinct
    # spellings such as Bander and Bonder without an identity match.
    return " ".join("-".join(part[:1].upper() + part[1:].lower() for part in word.split("-"))
                   for word in text.split(" "))


def _parse_size(value):
    if value is None or not str(value).strip():
        return None
    text = str(value).strip().replace('"', "")
    match = re.match(r"^(\d+(?:\.\d+)?|\d+\s*/\s*\d+)", text)
    if not match:
        return None
    token = match.group(1).replace(" ", "")
    if "/" in token:
        numerator, denominator = token.split("/", 1)
        denominator_value = Decimal(denominator)
        if denominator_value == 0:
            return None
        return Decimal(numerator) / denominator_value
    return Decimal(token)


def _parse_division_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    # Store dates as native DATE values in Silver. Accept common date-only and
    # timestamp spellings, including slash-separated dates, and discard only
    # the time portion. MySQL DATE values are rendered as YYYY-MM-DD; slash
    # formatting belongs in a query/export layer, not in the stored value.
    iso_text = text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text
    try:
        return datetime.fromisoformat(iso_text).date()
    except ValueError:
        pass
    patterns = (
        "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M",
        "%Y/%m/%d %H:%M:%S.%f", "%Y/%m/%d %H:%M:%S", "%Y/%m/%d %H:%M",
        "%Y/%m/%dT%H:%M:%S.%f", "%Y/%m/%dT%H:%M:%S", "%Y/%m/%dT%H:%M",
        "%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%m-%d-%Y", "%d-%b-%Y",
    )
    for pattern in patterns:
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    raise ValueError(f"invalid Piping and Fabrication date: {text!r}")


def _derive(values, stem, references):
    findings = []
    if stem == "project_site_master":
        coords = values.get("gps_coordinates")
        if coords:
            numbers = re.findall(r"-?\d+(?:\.\d+)?", str(coords))
            if len(numbers) != 2:
                findings.append(("FAB_GPS_FORMAT", "ERROR", "gps_coordinates must contain latitude and longitude"))
            else:
                values["latitude"], values["longitude"] = Decimal(numbers[0]), Decimal(numbers[1])
        else:
            findings.append(("FAB_GPS_FORMAT", "ERROR", "gps_coordinates is required for coordinate derivation"))
    elif stem == "client_master":
        terms = str(values.get("payment_terms") or "")
        match = re.search(r"\d+", terms)
        values["payment_terms_days"] = int(match.group()) if match else None
    elif stem == "welding_procedure_wps_master":
        values["is_pwht_applicable"] = int(not str(values.get("pwht_required") or "").strip().casefold().startswith("none"))
    elif stem == "piping_product_catalog":
        cost, selling = values.get("unit_cost_sar"), values.get("unit_selling_price_sar")
        values["gross_unit_margin_sar"] = selling - cost if selling is not None and cost is not None else None
        available, reorder = values.get("quantity_available"), values.get("reorder_level_qty")
        values["needs_reorder"] = int(available is not None and reorder is not None and available <= reorder)
        values["nps_primary_inches"] = _parse_size(values.get("nominal_pipe_size"))
        size_text = str(values.get("nominal_pipe_size") or "")
        branch_match = re.search(r"\bx\s*(\d+(?:\.\d+)?|\d+\s*/\s*\d+)", size_text, re.I)
        values["nps_branch_inches"] = _parse_size(branch_match.group(1)) if branch_match else None
    elif stem == "fabrication_job_order_header":
        start, target = values.get("start_date"), values.get("target_completion_date")
        values["planned_duration_days"] = (target - start).days if start and target else None
        diameter, contract = values.get("total_diameter_inches"), values.get("contract_value_sar")
        values["rate_per_dia_inch_sar"] = (contract / diameter).quantize(Decimal("0.01")) if diameter and contract is not None else None
    elif stem == "pipe_spool_tracking_lines":
        cut, weld = values.get("cutting_date"), values.get("welding_completion_date")
        values["fabrication_cycle_days"] = (weld - cut).days if cut and weld else None
        values["nps_primary_inches"] = _parse_size(values.get("nominal_pipe_size"))
        values["nps_branch_inches"] = None
    elif stem == "spool_qa_inspection_log":
        values["is_qa_passed"] = int(str(values.get("test_result") or "").casefold() == "pass")
    elif stem == "fabrication_sales_invoice":
        subtotal, vat = values.get("subtotal_amount_sar"), values.get("vat_15_percent_sar")
        values["expected_vat_15_sar"] = (subtotal * Decimal("0.15")).quantize(Decimal("0.01")) if subtotal is not None else None
        values["vat_variance_sar"] = vat - values["expected_vat_15_sar"] if vat is not None and values["expected_vat_15_sar"] is not None else None
        values["is_paid"] = int(str(values.get("payment_status") or "").casefold() == "paid")

    refs = references or {}
    def missing(value, collection, field):
        if value not in (None, "") and value not in refs.get(collection, {} if isinstance(refs.get(collection), dict) else set()):
            findings.append(("FAB_FOREIGN_KEY", "ERROR", f"{field} reference {value!r} does not exist"))

    if stem == "project_site_master":
        missing(values.get("client_id"), "client_ids", "client_id")
        lat, lon = values.get("latitude"), values.get("longitude")
        if lat is not None and not Decimal("16.0") <= lat <= Decimal("33.0"):
            findings.append(("FAB_GPS_LATITUDE", "ERROR", "latitude must be between 16.0 and 33.0"))
        if lon is not None and not Decimal("34.0") <= lon <= Decimal("56.0"):
            findings.append(("FAB_GPS_LONGITUDE", "ERROR", "longitude must be between 34.0 and 56.0"))
    elif stem == "piping_product_catalog":
        missing(values.get("dimension_id"), "dimension_ids", "dimension_id")
        if values.get("gross_unit_margin_sar") is not None and values["gross_unit_margin_sar"] < 0:
            findings.append(("FAB_NEGATIVE_MARGIN", "ERROR", "unit selling price must be at least unit cost"))
        on_hand, allocated, available = (values.get(k) for k in ("quantity_on_hand", "quantity_allocated", "quantity_available"))
        if None not in (on_hand, allocated, available) and (on_hand < allocated or on_hand - allocated != available):
            findings.append(("FAB_STOCK_BALANCE", "ERROR", "stock quantities do not reconcile"))
    elif stem == "fabrication_facility_master":
        for field in ("covered_shop_area_sqm", "monthly_spool_capacity_dia_inch", "certified_welding_bays", "hydrostatic_test_bays"):
            if values.get(field) is not None and values[field] <= 0:
                findings.append(("FAB_FACILITY_CAPACITY", "ERROR", f"{field} must be greater than zero"))
    elif stem == "fabrication_job_order_header":
        for field, collection in (("client_id", "client_ids"), ("project_site_id", "project_site_ids"),
                                  ("primary_metallurgy_code", "materials"), ("qualified_wps_id", "wps"),
                                  ("fabrication_facility_id", "facility_ids")):
            missing(values.get(field), collection, field)
        if values.get("total_diameter_inches") is not None and values["total_diameter_inches"] <= 0:
            findings.append(("FAB_JOB_DIAMETER", "ERROR", "total_diameter_inches must be greater than zero"))
        if values.get("contract_value_sar") is not None and values["contract_value_sar"] <= 0:
            findings.append(("FAB_JOB_CONTRACT_VALUE", "ERROR", "contract_value_sar must be greater than zero"))
        material = refs.get("materials", {}).get(values.get("primary_metallurgy_code"))
        wps = refs.get("wps", {}).get(values.get("qualified_wps_id"))
        if material and wps:
            family = str(material.get("material_family") or "").casefold()
            p_number = str(wps.get("base_material_p_number") or "").casefold()
            expected = {"carbon steel": "p-no. 1", "stainless steel": "p-no. 8", "alloy steel": "p-no. 4",
                        "duplex stainless steel": "p-no. 10h", "super duplex stainless steel": "p-no. 10h"}.get(family)
            if expected and expected not in p_number:
                findings.append(("FAB_JOB_WPS_MATERIAL_MISMATCH", "ERROR", "selected WPS is incompatible with selected base material"))
    elif stem == "pipe_spool_tracking_lines":
        missing(values.get("job_order_id"), "jobs", "job_order_id")
        missing(values.get("material_code"), "materials", "material_code")
        if values.get("total_weld_joints") is not None and values["total_weld_joints"] <= 0:
            findings.append(("FAB_SPOOL_WELD_JOINTS", "ERROR", "total_weld_joints must be greater than zero"))
        if values.get("spool_diameter_inches") is not None and values["spool_diameter_inches"] <= 0:
            findings.append(("FAB_SPOOL_DIAMETER", "ERROR", "spool_diameter_inches must be greater than zero"))
        if values.get("hydrostatic_test_pressure_bar") is not None and values["hydrostatic_test_pressure_bar"] < 0:
            findings.append(("FAB_SPOOL_PRESSURE", "ERROR", "hydrostatic_test_pressure_bar cannot be negative"))
        if not values.get("assigned_welder_id"):
            findings.append(("FAB_SPOOL_WELDER_REQUIRED", "ERROR", "assigned_welder_id is required"))
        if str(values.get("spool_status") or "").casefold() == "delivered" and values.get("spool_id") not in refs.get("qa_passed_signed_spools", set()):
            findings.append(("RULE_UNINSPECTED_SPOOL_DELIVERED", "CRITICAL", "delivered spool lacks a passing QA inspection with client signoff"))
    elif stem == "pipe_spool_bom_component_lines":
        missing(values.get("spool_id"), "spools", "spool_id")
        missing(values.get("item_sku"), "products", "item_sku")
        if values.get("component_quantity") is not None and values["component_quantity"] <= 0:
            findings.append(("FAB_BOM_QUANTITY", "ERROR", "component_quantity must be greater than zero"))
        spool_material = re.sub(r"[^a-z0-9]", "", str(refs.get("spools", {}).get(values.get("spool_id"), {}).get("material_code") or "").casefold())
        sku_grade = str(refs.get("products", {}).get(values.get("item_sku"), {}).get("material_grade") or "").casefold()
        sku_material = re.sub(r"[^a-z0-9]", "", sku_grade)
        spool_is_stainless = "ss316" in spool_material or "stainless" in spool_material
        sku_is_stainless_or_mixed = "stainless" in sku_grade or "ss316" in sku_material or "/" in sku_grade
        sku_is_carbon = "a106" in sku_material or ("carbonsteel" in sku_material and not sku_is_stainless_or_mixed)
        if spool_is_stainless and sku_is_carbon:
            findings.append(("RULE_ALLOY_MATERIAL_MISMATCH", "CRITICAL", "stainless spool cannot use carbon-steel BOM component"))
        quantity, unit_cost, extended = (values.get(k) for k in ("component_quantity", "unit_cost_sar", "extended_cost_sar"))
        if None not in (quantity, unit_cost, extended) and abs(Decimal(quantity) * unit_cost - extended) > Decimal("0.05"):
            findings.append(("FAB_BOM_EXTENDED_COST", "ERROR", "extended_cost_sar does not equal quantity times unit cost within 0.05"))
    elif stem == "spool_qa_inspection_log":
        missing(values.get("spool_id"), "spools", "spool_id")
        missing(values.get("job_order_id"), "jobs", "job_order_id")
        if not values.get("inspector_certification_badge"):
            findings.append(("FAB_QA_BADGE_REQUIRED", "ERROR", "inspector_certification_badge is required"))
        if values.get("test_result") not in {"Pass", "Fail", "Re-Weld Required"}:
            findings.append(("FAB_QA_RESULT", "ERROR", "test_result must be Pass, Fail, or Re-Weld Required"))
    elif stem == "fabrication_delivery_note":
        for field, collection in (("job_order_id", "jobs"), ("client_id", "client_ids"),
                                  ("destination_project_site_id", "project_site_ids"),
                                  ("dispatch_facility_id", "facility_ids")):
            missing(values.get(field), collection, field)
        if values.get("delivered_spools_count") is not None and values["delivered_spools_count"] <= 0:
            findings.append(("FAB_DELIVERY_COUNT", "ERROR", "delivered_spools_count must be greater than zero"))
        if values.get("total_diameter_inches_delivered") is not None and values["total_diameter_inches_delivered"] <= 0:
            findings.append(("FAB_DELIVERY_DIAMETER", "ERROR", "total_diameter_inches_delivered must be greater than zero"))
    elif stem == "fabrication_sales_invoice":
        for field, collection in (("job_order_id", "jobs"), ("client_id", "client_ids"), ("project_site_id", "project_site_ids")):
            missing(values.get(field), collection, field)
        if values.get("diameter_inches_billed") is not None and values["diameter_inches_billed"] <= 0:
            findings.append(("FAB_INVOICE_DIAMETER", "ERROR", "diameter_inches_billed must be greater than zero"))
        if values.get("subtotal_amount_sar") is not None and values["subtotal_amount_sar"] < 0:
            findings.append(("FAB_INVOICE_SUBTOTAL", "ERROR", "subtotal_amount_sar cannot be negative"))
        vat, expected_vat = values.get("vat_15_percent_sar"), values.get("expected_vat_15_sar")
        if vat is not None and expected_vat is not None and abs(vat - expected_vat) > Decimal("0.02"):
            findings.append(("FAB_INVOICE_VAT_RECONCILIATION", "ERROR", "VAT differs from 15 percent of subtotal by more than 0.02"))
        subtotal, total = values.get("subtotal_amount_sar"), values.get("total_invoice_amount_sar")
        if None not in (subtotal, vat, total) and abs(total - subtotal - vat) > Decimal("0.02"):
            findings.append(("FAB_INVOICE_TOTAL_RECONCILIATION", "ERROR", "invoice total does not equal subtotal plus VAT within 0.02"))
        job = refs.get("jobs", {}).get(values.get("job_order_id"))
        billed_total = refs.get("billed_diameter_totals", {}).get(values.get("job_order_id"))
        if job and billed_total is not None and billed_total > Decimal(str(job.get("total_diameter_inches") or 0)):
            findings.append(("RULE_OVERBILLED_DIAMETER", "CRITICAL", "invoices exceed job order total diameter"))
    return findings


def transform_value(value, data_type, field):
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    raw = value.strip() if isinstance(value, str) else value
    kind = data_type.strip().upper()
    if field == "schedule_wall_thickness":
        return value
    if kind in {"BOOLEAN", "BOOL"}:
        normalized = str(raw).casefold()
        if normalized in TRUE_VALUES:
            return 1
        if normalized in FALSE_VALUES:
            return 0
        raise ValueError(f"invalid boolean value {raw!r}")
    if field in {"contract_value_sar", "subtotal_amount_sar", "vat_15_percent_sar", "total_invoice_amount_sar"}:
        return _decimal_text(raw)
    if field == "nominal_pipe_size":
        # Keep nominal pipe sizes as text so fractional and compound sizes are
        # represented without loss in either tracking or catalog entities.
        text = re.sub(r'\s*"\s*', "", str(raw)).strip()
        text = re.sub(r"\s*[xX]\s*", " x ", text)
        return text
    if field in {"material_code", "wps_id", "dimension_id", "item_sku", "part_model_number", "aramco_approval_code", "facility_id"}:
        return str(raw).upper()
    if field in {"weld_joint_number", "carrier_lowbed_plate"}:
        return str(raw).upper()
    if field in {"spool_status", "delivery_status", "job_order_status", "payment_status", "test_result", "status"}:
        return _title(raw)
    if field in {"region", "nearest_city"}:
        return re.sub(r"\s+", " ", str(raw)).strip().title()
    if field in {"material_family", "typical_application", "facility_name", "city", "component_category",
                 "installation_status", "project_title", "application_category", "dimension_name", "tagline", "description"}:
        text = re.sub(r"\s+", " ", str(raw)).strip()
        return text[:1].upper() + text[1:].lower() if text else text
    if field == "client_name":
        return _canonical_client(raw)
    if field == "driver_name":
        return _canonical_person(raw)
    if field == "vat_registration_number":
        try:
            normalized = format(Decimal(str(raw)), "f") if "e" in str(raw).casefold() else str(raw)
            return normalized
        except InvalidOperation as exc:
            raise ValueError(f"invalid VAT registration number {raw!r}") from exc
    if field in {"start_date", "target_completion_date", "cutting_date", "fitup_date", "welding_completion_date",
                 "clearance_date", "delivery_date", "invoice_date"}:
        return _parse_division_date(raw)
    if kind.startswith("INT") and field in {"component_quantity", "quantity_on_hand", "quantity_allocated", "quantity_available", "quantity_sold_ytd", "reorder_level_qty"}:
        number = _decimal_text(raw)
        if number != number.to_integral_value():
            raise ValueError(f"{field} must contain whole numbers")
        return int(number)
    if field == "service_temperature_range":
        return re.sub(r"\s+", " ", str(raw)).strip()
    if kind.startswith("DECIMAL") and field in {
        "covered_shop_area_sqm", "open_laydown_yard_sqm", "monthly_spool_capacity_dia_inch",
        "overhead_crane_capacity_tons", "corrosion_allowance_mm", "preheat_temperature_c",
    }:
        return _decimal_text(raw)
    return shared.convert_value(raw, data_type)


def _validate_existing_rules(values, filename):
    findings = []
    stem = filename.removesuffix(".csv")
    required = {
        "piping_metallurgy_master": ("material_family", "standard_spec", "typical_application"),
        "welding_procedure_wps_master": ("procedure_title", "welding_process", "aramco_approval_code", "qualified_standard"),
    }
    for field in required.get(stem, ()):
        if not values.get(field):
            findings.append(("FAB_REQUIRED_BUSINESS_FIELD", "ERROR", f"{field} must be populated"))
    if stem == "piping_metallurgy_master":
        allowance = values.get("corrosion_allowance_mm")
        if allowance is not None and allowance < 0:
            findings.append(("FAB_CORROSION_ALLOWANCE", "ERROR", "corrosion_allowance_mm must be non-negative"))
        temp = values.get("service_temperature_range")
        if temp and not re.fullmatch(r"-?\d+(?:\.\d+)?\s*[CF]\s+to\s+-?\d+(?:\.\d+)?\s*[CF]", temp, re.I):
            findings.append(("FAB_TEMPERATURE_RANGE", "ERROR", "service_temperature_range must use '<number>C to <number>C' format"))
    if stem == "client_master":
        vat = values.get("vat_registration_number")
        if vat and not re.fullmatch(r"3[0-9]{13}3", vat):
            findings.append(("FAB_VAT_FORMAT", "WARN", "VAT number does not match the 15-digit Saudi format; source may have been truncated"))
    if stem == "welding_procedure_wps_master":
        preheat = values.get("preheat_temperature_c")
        if preheat is not None and preheat < 0:
            findings.append(("FAB_PREHEAT_NEGATIVE", "ERROR", "preheat_temperature_c must be non-negative"))
        thickness = values.get("thickness_range_qualified_mm")
        if thickness:
            nums = re.findall(r"\d+(?:\.\d+)?", thickness)
            if len(nums) >= 2 and Decimal(nums[0]) > Decimal(nums[1]):
                findings.append(("FAB_WPS_THICKNESS_RANGE", "ERROR", "qualified minimum thickness exceeds maximum"))
        if values.get("base_material_p_number") and not re.search(r"P\s*[-.]?\s*No\.?\s*\d+", values["base_material_p_number"], re.I):
            findings.append(("FAB_WPS_P_NUMBER", "ERROR", "base_material_p_number has no recognizable P-number"))
    if stem == "fabrication_job_order_header":
        start, target = values.get("start_date"), values.get("target_completion_date")
        if start and target and start > target:
            findings.append(("FABRICATION_JOB_DATE_ORDER", "ERROR", "start_date is after target_completion_date"))
    if stem == "pipe_spool_tracking_lines":
        dates = (values.get("cutting_date"), values.get("fitup_date"), values.get("welding_completion_date"))
        if dates[0] and dates[1] and dates[0] > dates[1]:
            findings.append(("RULE_SPOOL_DATE_ORDER", "ERROR", "cutting_date is after fitup_date"))
        if dates[1] and dates[2] and dates[1] > dates[2]:
            findings.append(("RULE_SPOOL_DATE_ORDER", "ERROR", "fitup_date is after welding_completion_date"))
        if values.get("total_weld_joints") is not None and values["total_weld_joints"] < 0:
            findings.append(("FABRICATION_SPOOL_NEGATIVE", "ERROR", "total_weld_joints cannot be negative"))
    if stem == "pipe_spool_bom_component_lines":
        for field in ("component_quantity", "unit_cost_sar", "extended_cost_sar"):
            if values.get(field) is not None and values[field] < 0:
                findings.append(("FABRICATION_BOM_NEGATIVE", "ERROR", f"{field} cannot be negative"))
    return findings


def validate_row(values, filename, references=None):
    stem = filename.removesuffix(".csv")
    findings = _validate_existing_rules(values, filename)
    findings.extend(_derive(values, stem, references or {}))
    if stem == "client_master":
        cr = values.get("cr_number")
        if cr and not re.fullmatch(r"\d{10}", str(cr)):
            findings.append(("FAB_CR_NUMBER_FORMAT", "ERROR", "cr_number must contain exactly 10 digits"))
        credit = values.get("credit_limit_sar")
        if credit is not None and credit < 0:
            findings.append(("FAB_CREDIT_LIMIT", "ERROR", "credit_limit_sar cannot be negative"))
    if stem == "piping_metallurgy_master" and values.get("standard_spec"):
        if not re.search(r"\b(?:ASTM|ASME|API|AWWA|DIN|EN|ISO|MIL)\b", values["standard_spec"], re.I):
            findings.append(("FAB_MATERIAL_SPEC", "ERROR", "standard_spec lacks a recognized standards authority"))
    if stem == "fabrication_category_master" and not values.get("dimension_name"):
        findings.append(("FAB_CATEGORY_NAME_REQUIRED", "ERROR", "dimension_name must be populated"))
    if stem == "welding_procedure_wps_master":
        diameter_range = str(values.get("diameter_range_qualified_inch") or "")
        lower = _parse_size(diameter_range)
        upper_text = re.split(r"\bto\b", diameter_range, maxsplit=1, flags=re.I)
        upper = _parse_size(upper_text[1]) if len(upper_text) == 2 else None
        if lower is None:
            findings.append(("FAB_WPS_DIAMETER_RANGE", "ERROR", "diameter range has no recognizable minimum"))
        elif upper is not None and lower > upper:
            findings.append(("FAB_WPS_DIAMETER_RANGE", "ERROR", "qualified minimum diameter exceeds maximum"))
        elif upper is None and not re.search(r"\b(?:above|and\s+above|minimum)\b", diameter_range, re.I) and len(re.findall(r"\d+(?:\.\d+)?", diameter_range)) > 1:
            findings.append(("FAB_WPS_DIAMETER_RANGE", "ERROR", "diameter range is malformed"))
    if stem == "fabrication_sales_invoice":
        invoice_number = values.get("invoice_number")
        if not invoice_number:
            findings.append(("FAB_INVOICE_NUMBER_REQUIRED", "ERROR", "invoice_number is required"))
        if invoice_number and invoice_number in (references or {}).get("duplicate_invoice_numbers", set()):
            findings.append(("FAB_INVOICE_NUMBER_DUPLICATE", "ERROR", "invoice_number is duplicated in Bronze"))
        if values.get("payment_status") not in {"Paid", "Pending", "Overdue"}:
            findings.append(("FAB_INVOICE_PAYMENT_STATUS", "ERROR", "payment_status must be Paid, Pending, or Overdue"))
    return findings
