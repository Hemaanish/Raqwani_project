from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
import os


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
    chunk_size: int = 5000

    @classmethod
    def load(cls) -> "Settings":
        load_dotenv()
        return cls(
            db_host=os.getenv("DB_HOST", "127.0.0.1"),
            db_port=int(os.getenv("DB_PORT", "3306")),
            db_user=os.getenv("DB_USER", "raqwani"),
            db_password=os.getenv("DB_PASSWORD", ""),
            db_name=os.getenv("DB_NAME", "bronze"),
            audit_db_name=os.getenv("AUDIT_DB_NAME", "bronze_stagging"),
            source_root=Path(os.getenv("SOURCE_ROOT", "../Raqwani data/Raqwani_Metro_Construction_Division")).resolve(),
            processed_root=Path(os.getenv("PROCESSED_ROOT", "processed_data/Raqwani_Metro_Construction_Division")).resolve(),
            chunk_size=int(os.getenv("CHUNK_SIZE", "5000")),
        )
