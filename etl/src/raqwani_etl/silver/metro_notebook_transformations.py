"""Metro-only standardization and derived-column rules."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def _key(value: str) -> str:
    return " ".join(value.split()).casefold()


PREFIXES = {
    "eng.": "Engineer",
    "insp.": "Inspector",
    "fmn.": "Foreman",
    "wpr.": "Work Permit Receiver",
    "hse.": "HSE Officer",
    "tech.": "Technician",
}

INSPECTION_TYPES = (
    'Hydrostatic Pressure Test of 12" RTR Underground Sewer Line',
    "Ansul R-102 Kitchen Wet Chemical Fire System Discharge Simulation",
    "Reinforced Concrete Pre-Pour Formwork & Rebar Inspection",
    "Cable Tray Installation, Grounding & Cable Pulling Inspection",
    "HCIS TCF Class-1 Security Fencing Tension & Grounding Test",
    "Air-Cooled Chiller Unit Performance & Sound Level Testing",
    "PEB Structural Steel Bolt Tightening & Torque Multiplier Check",
    "LACS Access Control Card Reader & Turnstile Functional Verification",
)

UOM_MAPS = {
    "linear meter (lm)": ("LM", Decimal("1"), "LM", None),
    "cubic meter (m3)": ("M3", Decimal("1"), "M3", None),
    "square meter (m2)": ("M2", Decimal("1"), "M2", None),
    "metric ton (mt)": ("MT", Decimal("1"), "MT", None),
    "coil (15 lm)": ("COIL", Decimal("15"), "LM", "15 LM"),
    "piece (3 lm)": ("EA", Decimal("3"), "LM", "3 LM"),
    "length (3m)": ("LEN", Decimal("3"), "M", "3 m"),
    "length (6m)": ("LEN", Decimal("6"), "M", "6 m"),
    "roll (10 m2)": ("RL", Decimal("10"), "M2", "10 m2"),
    "panel (2.4x3m)": ("PNL", Decimal("7.20"), "M2", "2.4 x 3 m"),
    "piece": ("EA", Decimal("1"), "EA", None),
    "unit": ("EA", Decimal("1"), "EA", None),
    "door set": ("SET", Decimal("1"), "SET", None),
    "panel cubicle": ("PNL", Decimal("1"), "PNL", None),
    "point / head": ("PT", Decimal("1"), "PT", None),
    "section test": ("TEST", Decimal("1"), "TEST", None),
    "system package": ("PKG", Decimal("1"), "PKG", None),
    "unit package": ("PKG", Decimal("1"), "PKG", None),
    "system kit": ("KIT", Decimal("1"), "KIT", None),
    "cylinder": ("CYL", Decimal("1"), "CYL", None),
}


def _split_person(value: object) -> tuple[str | None, str | None]:
    if value is None:
        return None, None
    cleaned = " ".join(str(value).split())
    if not cleaned:
        return None, None
    first, separator, remainder = cleaned.partition(" ")
    designation = PREFIXES.get(first.casefold())
    name = remainder.strip() if designation and separator else cleaned
    # Title-case Latin name tokens but preserve punctuation and non-Latin names.
    name = " ".join(token[:1].upper() + token[1:].lower() for token in name.split())
    return designation, name


def _payment_terms_days(value: object) -> int | None:
    if value is None:
        return None
    text = " ".join(str(value).split()).casefold()
    match = re.fullmatch(r"(?:net\s*)?(\d{1,3})(?:\s*days?)?", text)
    if match:
        return int(match.group(1))
    match = re.fullmatch(r"due\s+in\s+(\d{1,3})\s+days?", text)
    return int(match.group(1)) if match else None


def _coordinates(value: object) -> tuple[Decimal | None, Decimal | None]:
    if value is None:
        return None, None
    match = re.fullmatch(
        r"\s*\(?\s*([+-]?\d{1,3}(?:\.\d+)?)\s*[,; ]\s*"
        r"([+-]?\d{1,3}(?:\.\d+)?)\s*\)?\s*",
        str(value),
    )
    if not match:
        raise ValueError(f"invalid coordinate pair: {value!r}")
    try:
        return Decimal(match.group(1)), Decimal(match.group(2))
    except InvalidOperation as exc:
        raise ValueError(f"invalid coordinate pair: {value!r}") from exc


def _canonical_status(value: object) -> str | None:
    if value is None:
        return None
    cleaned = " ".join(str(value).split())
    known = {
        "paid": "Paid", "pending": "Pending", "overdue": "Overdue",
        "approved & accepted": "Approved & Accepted",
        "rejected": "Rejected", "conditional": "Conditional",
        "verified by site consultant": "Verified by Site Consultant",
        "inspected & received by metro qa/qc": "Inspected & Received By Metro QA/QC",
    }
    return known.get(cleaned.casefold(), cleaned.title())


def apply_notebook_transformations(values: dict, filename: str) -> list[tuple[str, str, str]]:
    """Normalize Metro values, populate derived values, and return warnings."""
    findings: list[tuple[str, str, str]] = []

    # Convert scientific notation directly to a decimal string, never through float.
    if filename == "client_master.csv":
        value = values.get("vat_registration_number")
        if value is not None and re.search(r"[eE][+-]?\d+$", str(value).strip()):
            try:
                values["vat_registration_number"] = format(Decimal(str(value).strip()), "f")
            except InvalidOperation:
                findings.append(("RULE_INVALID_VAT_FORMAT", "ERROR",
                                 f"vat_registration_number is not a valid decimal: {value!r}"))
        vat = values.get("vat_registration_number")
        if vat is not None and len(str(vat)) > 15:
            findings.append(("RULE_VAT_LENGTH", "ERROR",
                             "normalized VAT value exceeds VARCHAR(15); source value was not truncated"))
        if vat is not None and not re.fullmatch(r"3\d{13}3", str(vat).strip()):
            findings.append(("RULE_VAT_FORMAT_WARNING", "WARN",
                             "VAT value does not match the 15-digit Saudi pattern; source digits were preserved"))
        values["payment_terms_days"] = _payment_terms_days(values.get("payment_terms"))
        if values.get("payment_terms") and values["payment_terms_days"] is None:
            findings.append(("RULE_PAYMENT_TERMS_UNPARSED", "WARN",
                             f"payment_terms {values['payment_terms']!r} has no recognized day count"))

    if filename == "project_site_master.csv":
        try:
            latitude, longitude = _coordinates(values.get("gps_coordinates"))
            values["latitude"], values["longitude"] = latitude, longitude
        except ValueError as exc:
            values["latitude"], values["longitude"] = None, None
            findings.append(("RULE_INVALID_GPS_COORDINATES", "ERROR", str(exc)))
        for field in ("region", "nearest_city"):
            value = values.get(field)
            if isinstance(value, str):
                values[field] = " ".join(value.split()).title()
        values["project_lead_manager_designation"], values["project_lead_manager_clean_name"] = \
            _split_person(values.get("project_lead_manager"))
        values["status"] = _canonical_status(values.get("status"))

    if filename in {
        "metro_trade_discipline_master.csv",
        "metro_boq_bill_of_quantities_master.csv",
        "metro_construction_material_catalog.csv",
    }:
        for field in ("trade_code", "boq_code"):
            value = values.get(field)
            if isinstance(value, str):
                values[field] = value.strip().upper()

    status_fields = {
        "metro_prime_contract_header.csv": ("contract_status",),
        "metro_progress_measurement_lines.csv": ("measurement_status",),
        "metro_material_site_delivery_note.csv": ("site_receiving_status",),
        "metro_site_inspection_request_qa_log.csv": ("inspection_result",),
        "metro_interim_payment_certificate_invoice.csv": ("payment_status",),
    }
    for field in status_fields.get(filename, ()):
        values[field] = _canonical_status(values.get(field))

    if filename == "metro_site_inspection_request_qa_log.csv":
        value = values.get("inspection_type")
        if value is not None:
            canonical_types = {_key(item): item for item in INSPECTION_TYPES}
            values["inspection_type"] = canonical_types.get(_key(str(value)), " ".join(str(value).split()))
        values["lead_consultant_designation"], values["lead_consultant_clean_name"] = \
            _split_person(values.get("lead_consultant_inspector"))
        values["is_wir_approved"] = int(values.get("inspection_result") == "Approved & Accepted")

    if filename == "metro_skilled_manpower_master.csv":
        values["designation"], values["clean_name"] = _split_person(values.get("full_name"))
        payroll = values.get("monthly_payroll_sar")
        values["annual_payroll_sar"] = payroll * 12 if payroll is not None else None
        badge = values.get("aramco_or_sce_badge_number")
        if badge is not None:
            values["aramco_or_sce_badge_number"] = str(badge).strip().upper()

    uom_fields = {
        "metro_boq_bill_of_quantities_master.csv",
        "metro_construction_material_catalog.csv",
        "metro_material_site_delivery_note.csv",
    }
    if filename in uom_fields:
        source_uom = values.get("unit_of_measure")
        mapped = UOM_MAPS.get(_key(str(source_uom))) if source_uom is not None else None
        if mapped is None:
            values["uom_code"] = values["pack_conversion_qty"] = values["base_unit_code"] = None
            values["pack_size"] = None
            if source_uom is not None:
                findings.append(("RULE_UOM_UNMAPPED", "WARN",
                                 f"unit_of_measure {source_uom!r} has no configured mapping"))
        else:
            code, quantity, base_unit, pack_size = mapped
            values["uom_code"] = code
            values["pack_conversion_qty"] = quantity
            values["base_unit_code"] = base_unit
            values["pack_size"] = pack_size

    if filename == "metro_construction_material_catalog.csv":
        cost, price = values.get("unit_cost_sar"), values.get("unit_price_sar")
        values["gross_unit_margin_sar"] = price - cost if price is not None and cost is not None else None
        available, reorder = values.get("quantity_available"), values.get("reorder_level_qty")
        values["needs_reorder"] = int(available <= reorder) if available is not None and reorder is not None else None

    if filename == "metro_prime_contract_header.csv":
        start, end = values.get("start_date"), values.get("end_date")
        values["contract_duration_days"] = (end - start).days if start is not None and end is not None else None
        amount = values.get("total_contract_value_sar")
        values["expected_performance_bond_10pct"] = (amount * Decimal("0.10")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if amount is not None else None

    if filename == "metro_progress_measurement_lines.csv":
        planned, installed = values.get("contract_planned_quantity"), values.get("installed_cumulative_quantity")
        values["remaining_boq_quantity"] = max(Decimal("0"), planned - installed) if planned is not None and installed is not None else None
        values["is_over_boq_ceiling"] = int(installed > planned) if planned is not None and installed is not None else None

    if filename == "metro_material_site_delivery_note.csv":
        certificate = values.get("mill_test_certificate_ref")
        values["is_mill_cert_verified"] = int(certificate is not None and bool(str(certificate).strip()))

    if filename == "metro_interim_payment_certificate_invoice.csv":
        gross = values.get("gross_work_done_sar")
        net = values.get("net_subtotal_amount_sar")
        vat = values.get("vat_15_percent_sar")
        values["expected_retention_sar"] = (gross * Decimal("0.10")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if gross is not None else None
        values["expected_vat_15_sar"] = (net * Decimal("0.15")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if net is not None else None
        values["vat_variance_sar"] = vat - values["expected_vat_15_sar"] if vat is not None and values["expected_vat_15_sar"] is not None else None
        values["is_paid"] = int(values.get("payment_status") == "Paid")
        client_name = values.get("client_name")
        if isinstance(client_name, str):
            values["client_name"] = " ".join(client_name.split()).title()

    if filename == "metro_prime_contract_header.csv":
        client_name = values.get("client_name")
        if isinstance(client_name, str):
            values["client_name"] = " ".join(client_name.split()).title()

    return findings
