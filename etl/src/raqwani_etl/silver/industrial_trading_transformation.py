"""Industrial Trading transformations and row-level quality rules."""

from __future__ import annotations

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from raqwani_etl.silver import metro as shared


DIVISION_NAME = "Industrial Trading"
TARGET_PREFIX = "trading"
TRANSFORMATION_VERSION = "trading-silver-v2"
LOAD_ORDER = (
    "client_master.csv", "project_site_master.csv", "trading_category_master.csv",
    "trading_warehouse_master.csv", "trading_supplier_master.csv", "trading_product_master.csv",
    "trading_inventory_by_warehouse.csv", "trading_purchase_order_header.csv",
    "trading_purchase_order_lines.csv", "trading_sales_order_header.csv",
    "trading_sales_order_lines.csv", "trading_sales_invoice.csv", "trading_delivery_note.csv",
)

KEY_OVERRIDES = {
    "trading_warehouse_master.csv": ("warehouse_id",),
    "trading_inventory_by_warehouse.csv": ("inventory_id",),
    "trading_purchase_order_header.csv": ("po_id",),
}


def _extra(table: str, column: str, data_type: str, position: int) -> dict[str, str]:
    return {
        "table_name": table,
        "column_name": column,
        "data_type": data_type,
        "key_type": "ATTRIBUTE",
        "is_nullable": "YES",
        "position": str(position),
    }


SUPPLEMENTAL_COLUMNS = {
    "client_master.csv": (
        {**_extra("client_master.csv", "is_vat_excel_truncated", "BOOLEAN", 13), "is_nullable": "NO"},
    ),
    "project_site_master.csv": (
        _extra("project_site_master.csv", "latitude", "DECIMAL(9,6)", 9),
        _extra("project_site_master.csv", "longitude", "DECIMAL(9,6)", 10),
    ),
    "trading_warehouse_master.csv": (
        _extra("trading_warehouse_master.csv", "warehouse_manager_designation", "VARCHAR(100)", 9),
        _extra("trading_warehouse_master.csv", "warehouse_manager_name", "VARCHAR(255)", 10),
    ),
    "trading_product_master.csv": (
        _extra("trading_product_master.csv", "uom_code", "VARCHAR(16)", 8),
    ),
}
DERIVED_COLUMNS = {
    "client_master.csv": {"is_vat_excel_truncated"},
    "project_site_master.csv": {
        "latitude", "longitude", "project_lead_manager_designation", "project_lead_manager_name",
    },
    "trading_warehouse_master.csv": {"warehouse_manager_designation", "warehouse_manager_name"},
    "trading_product_master.csv": {"uom_code"},
}
SOURCE_ONLY_COLUMNS = {
    "project_site_master.csv": {"project_lead_manager"},
    "trading_warehouse_master.csv": {"warehouse_manager"},
}

# Keep country names as text and parse the wrongly typed stock-count date as DATE.
COLUMN_TYPE_OVERRIDES = {
    "trading_supplier_master.csv": {"country_of_origin": "VARCHAR(255)"},
    "trading_warehouse_master.csv": {"storage_capacity_sqft": "INT"},
    "trading_product_master.csv": {
        "unit_cost_sar": "DECIMAL(12,2)", "unit_selling_price_sar": "DECIMAL(12,2)",
        "total_sales_value_sar": "DECIMAL(14,2)",
        "quantity_on_hand": "INT", "quantity_allocated": "INT", "quantity_available": "INT",
        "quantity_sold_ytd": "INT", "reorder_level_qty": "INT", "safety_stock_qty": "INT",
    },
    "trading_inventory_by_warehouse.csv": {
        "quantity_on_hand": "INT", "quantity_allocated": "INT", "quantity_available": "INT",
        "last_stock_count_date": "DATE",
    },
    "trading_purchase_order_lines.csv": {
        "ordered_quantity": "INT", "received_quantity": "INT",
        "unit_cost_sar": "DECIMAL(14,2)", "line_total_sar": "DECIMAL(14,2)",
    },
    "trading_purchase_order_header.csv": {"po_total_amount_sar": "DECIMAL(14,2)"},
    "trading_sales_order_header.csv": {
        "order_subtotal_sar": "DECIMAL(14,2)", "vat_15_percent_sar": "DECIMAL(14,2)",
        "order_total_sar": "DECIMAL(14,2)",
    },
    "trading_sales_order_lines.csv": {
        "ordered_quantity": "INT", "shipped_quantity": "INT",
        "unit_selling_price_sar": "DECIMAL(14,2)", "line_subtotal_sar": "DECIMAL(14,2)",
    },
    "trading_sales_invoice.csv": {
        "subtotal_amount_sar": "DECIMAL(14,2)", "vat_15_percent_sar": "DECIMAL(14,2)",
        "total_invoice_amount_sar": "DECIMAL(14,2)",
    },
}

_MONEY_FIELDS = {
    "credit_limit_sar", "unit_cost_sar", "unit_selling_price_sar", "total_sales_value_sar",
    "po_total_amount_sar", "line_total_sar", "order_subtotal_sar", "vat_15_percent_sar",
    "order_total_sar", "line_subtotal_sar", "subtotal_amount_sar", "total_invoice_amount_sar",
}
_STATUS_FIELDS = {
    "payment_status", "order_status", "line_status", "delivery_status", "po_status", "stock_status", "status",
}

_UOM_MAP = {
    "each": "EA", "piece": "EA", "unit": "EA", "box": "BOX", "set": "SET",
    "meter": "MTR", "metre": "MTR", "roll": "ROL", "pair": "PR", "length": "LEN",
    "kit": "KIT", "drum": "DRM", "tube": "TUB", "bag": "BAG", "bottle": "BTL",
    "spool": "SPL", "sausage": "SAU", "can": "CAN", "pack": "PK", "carton": "CTN",
}
_STATUS_ALIASES = {
    "partially shipped": "PARTIALLY_SHIPPED",
    "in transit": "IN_TRANSIT",
    "in-transit": "IN_TRANSIT",
    "paid": "PAID", "pending": "PENDING", "overdue": "OVERDUE",
    "delivered": "DELIVERED", "processing": "PROCESSING",
    "fulfilled": "FULFILLED", "received": "RECEIVED",
}
_TITLE_CASE_FIELDS = {
    "client_name", "supplier_name", "driver_name", "received_by_representative",
    "warehouse_manager",
}


def _expand_scientific_id(value: str) -> str:
    text = value.strip()
    if not re.search(r"[eE][+-]?\d+$", text):
        return re.sub(r"\.0$", "", text) if re.fullmatch(r"\d+\.0", text) else text
    try:
        number = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"invalid scientific-notation identifier: {value!r}") from exc
    if not number.is_finite() or number != number.to_integral_value():
        raise ValueError(f"scientific-notation identifier is not a whole number: {value!r}")
    return format(number, "f").split(".")[0]


def _status(value: str) -> str:
    text = " ".join(value.strip().split())
    return _STATUS_ALIASES.get(text.casefold(), re.sub(r"[^A-Z0-9]+", "_", text.upper()).strip("_"))


def transform_value(value, data_type, field):
    if value is None:
        return None
    if isinstance(value, str):
        value = " ".join(value.strip().split())
        if not value:
            return None
    if field == "vat_registration_number":
        return _expand_scientific_id(str(value))
    if field == "is_active":
        return shared.convert_value(value, "BOOLEAN")
    if field == "contact_email":
        return str(value).strip().lower()
    if field == "currency":
        return str(value).strip().upper()
    if field == "category_id":
        return str(value).strip().upper()
    if field in _STATUS_FIELDS:
        return _status(str(value))
    if field == "transport_vehicle_plate":
        return re.sub(r"[-\s]+", "-", str(value).strip().upper())
    if field == "contact_phone":
        text = " ".join(str(value).strip().split())
        digits = re.sub(r"\D", "", text)
        if digits.startswith("00966"):
            digits = digits[2:]
        if digits.startswith("966"):
            digits = digits[3:]
        elif digits.startswith("0"):
            digits = digits[1:]
        if len(digits) == 9:
            return f"+966 {digits[:2]} {digits[2:5]} {digits[5:]}"
        return text
    if field == "payment_terms":
        terms = re.fullmatch(r"NET\s*(30|45|60)(?:\s*DAYS?)?", str(value).strip(), re.IGNORECASE)
        return f"Net {terms.group(1)}" if terms else str(value).strip()
    if field == "last_stock_count_date" and re.fullmatch(r"\d{8}", str(value).strip()):
        try:
            return datetime.strptime(str(value).strip(), "%Y%m%d").date()
        except ValueError as exc:
            raise ValueError(f"invalid YYYYMMDD stock-count date: {value!r}") from exc
    if data_type.strip().upper() in {"INT", "BIGINT"}:
        number = str(value).replace(",", "").replace(" ", "")
        if not re.fullmatch(r"[+-]?\d+(?:\.0+)?", number):
            raise ValueError(f"invalid integer: {value!r}")
        return int(Decimal(number))
    if field in _TITLE_CASE_FIELDS:
        return str(value).title()
    # The shared decimal parser removes SAR, commas, and spaces with Decimal,
    # while the shared date parser handles the profiled Metro/Trading formats.
    return shared.convert_value(value, data_type)


def transform_row(values: dict, raw: dict, filename: str) -> list[tuple[str, str, str]]:
    findings: list[tuple[str, str, str]] = []
    stem = filename.removesuffix(".csv")
    if stem == "client_master":
        raw_vat = raw.get("vat_registration_number")
        raw_vat_text = "" if raw_vat is None else str(raw_vat).strip()
        values["is_vat_excel_truncated"] = int(
            bool(re.search(r"[eE][+-]?\d+$", raw_vat_text))
        )
    elif stem == "project_site_master":
        values["latitude"] = values["longitude"] = None
        values["project_lead_manager_designation"], values["project_lead_manager_name"] = _split_person(
            raw.get("project_lead_manager")
        )
        coordinates = raw.get("gps_coordinates")
        if coordinates is not None and str(coordinates).strip():
            parts = [part.strip() for part in str(coordinates).split(",")]
            if len(parts) != 2:
                findings.append(("TRADING_GPS_FORMAT", "ERROR", "gps_coordinates must contain latitude, longitude"))
            else:
                try:
                    values["latitude"], values["longitude"] = (Decimal(part) for part in parts)
                    if not all(value.is_finite() for value in (values["latitude"], values["longitude"])):
                        raise InvalidOperation
                except InvalidOperation:
                    findings.append(("TRADING_GPS_FORMAT", "ERROR", "gps_coordinates contains a nonnumeric coordinate"))
    elif stem == "trading_warehouse_master":
        values["warehouse_manager_designation"], values["warehouse_manager_name"] = _split_person(
            raw.get("warehouse_manager")
        )
    elif stem == "trading_product_master":
        uom = values.get("unit_of_measure")
        values["uom_code"] = _UOM_MAP.get(str(uom).casefold()) if uom is not None else None
        if uom and values["uom_code"] is None:
            findings.append(("TRADING_UOM_UNMAPPED", "WARN", f"unit_of_measure has no canonical mapping: {uom!r}"))
    return findings


def _split_person(value) -> tuple[str | None, str | None]:
    if value is None:
        return None, None
    text = " ".join(str(value).strip().split())
    if not text:
        return None, None
    prefixes = {
        "eng": "Engineer", "engineer": "Engineer", "insp": "Inspector",
        "inspector": "Inspector", "mgr": "Manager", "manager": "Manager",
        "mr": "Mr.", "mrs": "Mrs.", "ms": "Ms.", "dr": "Doctor",
        "tech": "Technician", "fmn": "Foreman", "wpr": "Work Permit Receiver",
        "hse": "HSE Officer",
    }
    match = re.match(r"^([A-Za-z]+)\.?\s+(.+)$", text)
    if match and match.group(1).casefold() in prefixes:
        return prefixes[match.group(1).casefold()], match.group(2).strip().title()
    return None, text.title()


def _money_close(actual, expected, tolerance=Decimal("0.02")) -> bool:
    return abs(actual - expected) <= tolerance


def validate_row(values: dict, filename: str) -> list[tuple[str, str, str]]:
    findings: list[tuple[str, str, str]] = []
    stem = filename.removesuffix(".csv")

    def error(rule: str, reason: str) -> None:
        findings.append((rule, "ERROR", reason))

    def warning(rule: str, reason: str) -> None:
        findings.append((rule, "WARN", reason))

    if stem == "client_master":
        cr = values.get("cr_number")
        if cr and not re.fullmatch(r"\d{10}", str(cr)):
            error("TRADING_CR_FORMAT", "cr_number must contain exactly 10 digits")
        vat = values.get("vat_registration_number")
        if vat and not re.fullmatch(r"3\d{13}3", str(vat)):
            warning("TRADING_VAT_FORMAT", "vat_registration_number is not a 15-digit Saudi VAT number; verify the ERP source")
        if values.get("is_vat_excel_truncated"):
            warning("TRADING_VAT_EXCEL_SCIENTIFIC", "VAT source used scientific notation and may have lost digits in Excel")
        credit = values.get("credit_limit_sar")
        if credit is not None and credit <= 0:
            error("TRADING_CREDIT_LIMIT_NON_POSITIVE", "credit_limit_sar must be greater than zero")
        vendor = values.get("aramco_vendor_id")
        if vendor and not re.fullmatch(r"(?:\d{8}|GOV-\d{3})", str(vendor), re.IGNORECASE):
            warning("TRADING_VENDOR_ID_FORMAT", "aramco_vendor_id is neither an 8-digit ID nor a GOV-NNN code")

    elif stem == "project_site_master":
        latitude, longitude = values.get("latitude"), values.get("longitude")
        if latitude is not None and not Decimal("16") <= latitude <= Decimal("33"):
            error("TRADING_GPS_LATITUDE_RANGE", "latitude must be between 16 and 33")
        if longitude is not None and not Decimal("34") <= longitude <= Decimal("56"):
            error("TRADING_GPS_LONGITUDE_RANGE", "longitude must be between 34 and 56")

    elif stem == "trading_category_master":
        category_id = values.get("category_id")
        if category_id and not re.fullmatch(r"TRD-CAT-\d{3}", str(category_id), re.IGNORECASE):
            error("TRADING_CATEGORY_ID_FORMAT", "category_id must match TRD-CAT-NNN")
        if not values.get("category_name"):
            error("TRADING_CATEGORY_NAME_REQUIRED", "category_name is required")

    elif stem == "trading_warehouse_master":
        capacity = values.get("storage_capacity_sqft")
        if capacity is not None and capacity <= 0:
            error("TRADING_WAREHOUSE_CAPACITY", "storage_capacity_sqft must be greater than zero")
        phone = values.get("contact_phone")
        if phone and not re.fullmatch(r"\+966 \d{2} \d{3} \d{4}", phone):
            error("TRADING_WAREHOUSE_PHONE", "contact_phone must normalize to +966 NN NNN NNNN")

    elif stem == "trading_supplier_master":
        email = values.get("contact_email")
        if email and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            error("TRADING_SUPPLIER_EMAIL", "contact_email is not a valid email address")
        currency = values.get("currency")
        if currency and str(currency).upper() != "SAR":
            error("TRADING_SUPPLIER_CURRENCY", "currency must be SAR")
        terms = values.get("payment_terms")
        if terms and not re.fullmatch(r"NET\s+(30|45|60)", str(terms).upper()):
            error("TRADING_SUPPLIER_PAYMENT_TERMS", "payment_terms must be Net 30, Net 45, or Net 60")

    elif stem in {"trading_product_master", "trading_inventory_by_warehouse"}:
        fields = ("quantity_on_hand", "quantity_allocated", "quantity_available")
        quantities = [values.get(field) for field in fields]
        if any(value is not None and value < 0 for value in quantities):
            error("TRADING_STOCK_NEGATIVE", "stock quantities cannot be negative")
        if None not in quantities and quantities[0] - quantities[1] != quantities[2]:
            error("TRADING_STOCK_BALANCE", "quantity_available must equal quantity_on_hand minus quantity_allocated")
        if stem == "trading_product_master":
            cost, price = values.get("unit_cost_sar"), values.get("unit_selling_price_sar")
            if cost is not None and price is not None and price <= cost:
                error("TRADING_PRODUCT_MARGIN", "unit_selling_price_sar must be greater than unit_cost_sar")
            reorder, safety = values.get("reorder_level_qty"), values.get("safety_stock_qty")
            if reorder is not None and safety is not None and reorder < safety:
                error("TRADING_REORDER_SAFETY", "reorder_level_qty must be at least safety_stock_qty")
            for field in ("quantity_sold_ytd", "total_sales_value_sar", "reorder_level_qty", "safety_stock_qty"):
                if values.get(field) is not None and values[field] < 0:
                    error("TRADING_PRODUCT_NEGATIVE_METRIC", f"{field} cannot be negative")

    elif stem == "trading_purchase_order_header":
        po_date, delivery_date = values.get("po_date"), values.get("delivery_date")
        if po_date and delivery_date and delivery_date < po_date:
            error("TRADING_PO_DATE_ORDER", "delivery_date cannot be before po_date")
        amount = values.get("po_total_amount_sar")
        if amount is not None and amount <= 0:
            error("TRADING_PO_TOTAL", "po_total_amount_sar must be greater than zero")
        if values.get("po_status") not in {"RECEIVED", "IN_TRANSIT"}:
            warning("TRADING_PO_STATUS", "po_status is outside the profiled RECEIVED/IN_TRANSIT values")

    elif stem == "trading_purchase_order_lines":
        ordered, received = values.get("ordered_quantity"), values.get("received_quantity")
        cost, total = values.get("unit_cost_sar"), values.get("line_total_sar")
        if ordered is not None and ordered <= 0:
            error("TRADING_PO_ORDERED_QTY", "ordered_quantity must be greater than zero")
        if received is not None and received < 0:
            error("TRADING_PO_RECEIVED_QTY", "received_quantity cannot be negative")
        if ordered is not None and received is not None and received > ordered:
            error("TRADING_PO_RECEIVED_EXCEEDS_ORDERED", "received_quantity cannot exceed ordered_quantity")
        if None not in (ordered, cost, total) and not _money_close(total, (ordered * cost).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)):
            error("TRADING_PO_LINE_RECON", "line_total_sar differs from ordered_quantity multiplied by unit_cost_sar")

    elif stem == "trading_sales_order_header":
        order_date, due_date = values.get("order_date"), values.get("delivery_due_date")
        if order_date and due_date and due_date < order_date:
            error("TRADING_ORDER_DATE_ORDER", "delivery_due_date cannot be before order_date")
        subtotal, vat, total = (values.get("order_subtotal_sar"), values.get("vat_15_percent_sar"), values.get("order_total_sar"))
        if subtotal is not None and vat is not None:
            expected_vat = (subtotal * Decimal("0.15")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if not _money_close(vat, expected_vat):
                error("TRADING_ORDER_VAT_RECON", f"VAT {vat} differs from 15% of subtotal ({expected_vat})")
        if None not in (subtotal, vat, total) and not _money_close(total, subtotal + vat):
            error("TRADING_ORDER_TOTAL_RECON", "order_total_sar must equal subtotal plus VAT")
        if values.get("order_status") not in {"DELIVERED", "PROCESSING"}:
            warning("TRADING_ORDER_STATUS", "order_status is outside the profiled DELIVERED/PROCESSING values")

    elif stem == "trading_sales_order_lines":
        ordered, shipped = values.get("ordered_quantity"), values.get("shipped_quantity")
        price, subtotal = values.get("unit_selling_price_sar"), values.get("line_subtotal_sar")
        if ordered is not None and ordered <= 0:
            error("TRADING_SALES_ORDERED_QTY", "ordered_quantity must be greater than zero")
        if shipped is not None and shipped < 0:
            error("TRADING_SALES_SHIPPED_QTY", "shipped_quantity cannot be negative")
        if ordered is not None and shipped is not None and shipped > ordered:
            error("TRADING_SALES_SHIPPED_EXCEEDS_ORDERED", "shipped_quantity cannot exceed ordered_quantity")
        if None not in (ordered, price, subtotal) and not _money_close(subtotal, (ordered * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)):
            error("TRADING_SALES_LINE_RECON", "line_subtotal_sar differs from ordered_quantity multiplied by unit_selling_price_sar")
        if ordered is not None and shipped is not None:
            expected = "FULFILLED" if shipped == ordered else "PARTIALLY_SHIPPED"
            if values.get("line_status") != expected:
                error("TRADING_SALES_LINE_STATUS", f"line_status should be {expected} for shipped_quantity={shipped} and ordered_quantity={ordered}")
        if values.get("line_status") not in {"FULFILLED", "PARTIALLY_SHIPPED"}:
            warning("TRADING_SALES_LINE_STATUS_UNKNOWN", "line_status is outside the profiled fulfillment values")

    elif stem == "trading_sales_invoice":
        subtotal, vat, total = (values.get("subtotal_amount_sar"), values.get("vat_15_percent_sar"), values.get("total_invoice_amount_sar"))
        if subtotal is not None and vat is not None:
            expected_vat = (subtotal * Decimal("0.15")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if not _money_close(vat, expected_vat):
                error("TRADING_INVOICE_VAT_RECON", f"VAT {vat} differs from 15% of subtotal ({expected_vat})")
        if None not in (subtotal, vat, total) and not _money_close(total, subtotal + vat):
            error("TRADING_INVOICE_TOTAL_RECON", "total_invoice_amount_sar must equal subtotal plus VAT")
        if values.get("payment_status") not in {"PAID", "PENDING", "OVERDUE"}:
            warning("TRADING_INVOICE_PAYMENT_STATUS", "payment_status is outside PAID/PENDING/OVERDUE")

    elif stem == "trading_delivery_note":
        plate = values.get("transport_vehicle_plate")
        if plate and not re.fullmatch(r"KSA-TRN-\d{3}", plate):
            warning("TRADING_VEHICLE_PLATE_FORMAT", "transport_vehicle_plate does not match KSA-TRN-NNN")
        if values.get("delivery_status") not in {"DELIVERED", "IN_TRANSIT"}:
            warning("TRADING_DELIVERY_STATUS", "delivery_status is outside DELIVERED/IN_TRANSIT")

    # Keep all money values numeric and nonnegative unless a credit or refund
    # workflow explicitly permits a negative amount.
    for field in _MONEY_FIELDS:
        amount = values.get(field)
        if amount is not None and amount < 0 and field != "credit_limit_sar":
            error("TRADING_NEGATIVE_AMOUNT", f"{field} cannot be negative")
    return findings
