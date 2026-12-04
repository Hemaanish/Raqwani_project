"""Piping and Fabrication entity order and quality-related validations."""

from raqwani_etl.silver import metro as shared

DIVISION_NAME = "Piping and Fabrication"
TARGET_PREFIX = "fabrication"
TRANSFORMATION_VERSION = "fabrication-silver-v3-numeric-bom-fields"
LOAD_ORDER = (
    "client_master.csv", "project_site_master.csv", "fabrication_category_master.csv",
    "piping_metallurgy_master.csv", "welding_procedure_wps_master.csv",
    "fabrication_facility_master.csv", "piping_product_catalog.csv",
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

# The source data contains numeric values for these fields despite their text
# types in the source dictionary. These overrides apply to Silver only.
COLUMN_TYPE_OVERRIDES = {
    "pipe_spool_tracking_lines.csv": {
        "total_weld_joints": "INT",
        "hydrostatic_test_pressure_bar": "DECIMAL(10,2)",
    },
    "pipe_spool_bom_component_lines.csv": {
        "component_quantity": "DECIMAL(14,2)",
        "unit_cost_sar": "DECIMAL(18,2)",
        "extended_cost_sar": "DECIMAL(18,2)",
    },
}
# Add the CSV inspection identifier omitted from the original dictionary. If
# the deployed Bronze table predates this field, refresh that table schema first.
SUPPLEMENTAL_COLUMNS = {
    "spool_qa_inspection_log.csv": ({
        "table_name": "spool_qa_inspection_log.csv", "column_name": "inspection_id",
        "data_type": "VARCHAR(50)", "key_type": "PRIMARY KEY", "is_nullable": "NO",
        "position": "1",
    },),
}


def transform_value(value, data_type, field):
    return shared.convert_value(value, data_type)


def validate_row(values, filename):
    findings = []
    stem = filename.removesuffix(".csv")
    if stem == "fabrication_job_order_header":
        start, target = values.get("start_date"), values.get("target_completion_date")
        if start and target and start > target:
            findings.append(("FABRICATION_JOB_DATE_ORDER", "ERROR", "start_date is after target_completion_date"))
    if stem == "pipe_spool_tracking_lines":
        dates = (values.get("cutting_date"), values.get("fitup_date"), values.get("welding_completion_date"))
        if dates[0] and dates[1] and dates[0] > dates[1]:
            findings.append(("FABRICATION_CUTTING_FITUP_ORDER", "ERROR", "cutting_date is after fitup_date"))
        if dates[1] and dates[2] and dates[1] > dates[2]:
            findings.append(("FABRICATION_FITUP_WELDING_ORDER", "ERROR", "fitup_date is after welding_completion_date"))
        for field in ("total_weld_joints", "spool_diameter_inches", "hydrostatic_test_pressure_bar"):
            if values.get(field) is not None and values[field] < 0:
                findings.append(("FABRICATION_SPOOL_NEGATIVE", "ERROR", f"{field} cannot be negative"))
    if stem == "pipe_spool_bom_component_lines":
        for field in ("component_quantity", "unit_cost_sar", "extended_cost_sar"):
            if values.get(field) is not None and values[field] < 0:
                findings.append(("FABRICATION_BOM_NEGATIVE", "ERROR", f"{field} cannot be negative"))
    return findings
