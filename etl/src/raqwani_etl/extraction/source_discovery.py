from pathlib import Path

from raqwani_etl.divisions.metro_construction.entities import SOURCE_FILES


def discover_sources(
    source_root: Path,
    source_files: tuple[str, ...] = SOURCE_FILES,
) -> list[Path]:
    """Return only the explicitly configured operational CSVs."""
    return [source_root / name for name in source_files if (source_root / name).is_file()]
