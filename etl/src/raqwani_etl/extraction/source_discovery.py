from pathlib import Path

from raqwani_etl.divisions.metro_construction.entities import SOURCE_FILES


def discover_sources(source_root: Path) -> list[Path]:
    """Return only the ten explicitly configured operational CSVs."""
    return [source_root / name for name in SOURCE_FILES if (source_root / name).is_file()]
