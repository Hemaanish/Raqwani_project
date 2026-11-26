"""Division registry and shared configuration for Raqwani Bronze ETL."""
from dataclasses import dataclass, field


METADATA_COLUMNS = (
    "_source_file_name",
    "_source_system",
    "_division_name",
    "_load_id",
    "_ingested_at",
)


@dataclass(frozen=True)
class DivisionConfig:
    key: str
    short_label: str
    division_name: str
    source_system: str
    pipeline_name: str
    log_filename: str
    dictionary_filename: str
    default_source_root: str
    default_processed_root: str
    source_files: tuple[str, ...]
    env_prefix: str = ""
    supplemental_columns: dict[str, tuple[dict[str, str], ...]] = field(default_factory=dict)
    supplemental_entities: dict[str, tuple[dict[str, str], ...]] = field(default_factory=dict)


def get_division(name: str) -> DivisionConfig:
    from raqwani_etl.divisions.ecotech.entities import DIVISION_CONFIG as ECOTECH_CONFIG
    from raqwani_etl.divisions.heavy_equipment_rental.entities import DIVISION_CONFIG as RENTAL_CONFIG
    from raqwani_etl.divisions.healthcare_medical_supplies.entities import DIVISION_CONFIG as HEALTHCARE_CONFIG
    from raqwani_etl.divisions.metro_construction.entities import DIVISION_CONFIG as METRO_CONFIG
    from raqwani_etl.divisions.piping_fabrication.entities import DIVISION_CONFIG as PIPING_CONFIG
    from raqwani_etl.divisions.trading.entities import DIVISION_CONFIG as TRADING_CONFIG

    registry = {
        METRO_CONFIG.key: METRO_CONFIG,
        "metro": METRO_CONFIG,
        ECOTECH_CONFIG.key: ECOTECH_CONFIG,
        "ecotech_shutdown": ECOTECH_CONFIG,
        RENTAL_CONFIG.key: RENTAL_CONFIG,
        "heavy_equipment": RENTAL_CONFIG,
        "equipment_rental": RENTAL_CONFIG,
        HEALTHCARE_CONFIG.key: HEALTHCARE_CONFIG,
        "healthcare": HEALTHCARE_CONFIG,
        "medical_supplies": HEALTHCARE_CONFIG,
        TRADING_CONFIG.key: TRADING_CONFIG,
        "industrial_trading": TRADING_CONFIG,
        PIPING_CONFIG.key: PIPING_CONFIG,
        "piping_and_fabrication": PIPING_CONFIG,
        "fabrication": PIPING_CONFIG,
    }
    normalized = name.strip().lower().replace("-", "_")
    if normalized not in registry:
        supported = ", ".join(sorted({cfg.key for cfg in registry.values()}))
        raise ValueError(f"Unsupported division {name!r}. Supported divisions: {supported}")
    return registry[normalized]
