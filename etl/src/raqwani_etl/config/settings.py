from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv

from raqwani_etl.divisions import DivisionConfig, get_division


@dataclass(frozen=True)
class Settings:
    db_host: str
    db_port: int
    db_user: str
    db_password: str
    db_name: str
    audit_db_name: str
    source_root: Path
    processed_root: Path
    division: DivisionConfig
    chunk_size: int = 5000

    @classmethod
    def load(cls, division: str | None = None) -> "Settings":
        load_dotenv()
        env_division = os.getenv("DIVISION")
        selected_division = division or env_division or "metro_construction"
        division_config = get_division(selected_division)

        prefix = division_config.env_prefix
        source_override = os.getenv(f"{prefix}SOURCE_ROOT") if prefix else None
        processed_override = os.getenv(f"{prefix}PROCESSED_ROOT") if prefix else None

        # Only inherit generic SOURCE_ROOT/PROCESSED_ROOT for Metro or when DIVISION was explicitly configured.
        if not source_override and (not prefix or env_division == division_config.key):
            source_override = os.getenv("SOURCE_ROOT")
        if not processed_override and (not prefix or env_division == division_config.key):
            processed_override = os.getenv("PROCESSED_ROOT")

        return cls(
            db_host=os.getenv("DB_HOST", "127.0.0.1"),
            db_port=int(os.getenv("DB_PORT", "3306")),
            db_user=os.getenv("DB_USER", "raqwani"),
            db_password=os.getenv("DB_PASSWORD", ""),
            db_name=os.getenv("DB_NAME", "bronze"),
            audit_db_name=os.getenv("AUDIT_DB_NAME", "bronze_stagging"),
            source_root=Path(source_override or division_config.default_source_root).resolve(),
            processed_root=Path(processed_override or division_config.default_processed_root).resolve(),
            division=division_config,
            chunk_size=int(os.getenv("CHUNK_SIZE", "5000")),
        )
