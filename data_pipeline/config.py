from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path("/srv/data-explorer")
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "nyc_tlc" / "yellow"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
LOG_DIR = PROJECT_ROOT / "logs" / "etl"

TLC_BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"
TAXI_ZONE_LOOKUP_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"


@dataclass(frozen=True)
class DatabaseConfig:
    url: str = os.getenv(
        "LOADER_DATABASE_URL",
        "postgresql://data_explorer_loader:change_loader_password@localhost:5432/data_explorer",
    )


def trip_file_url(year: int, month: int) -> str:
    return f"{TLC_BASE_URL}/yellow_tripdata_{year}-{month:02d}.parquet"


def raw_trip_path(year: int, month: int) -> Path:
    return RAW_DIR / str(year) / f"yellow_tripdata_{year}-{month:02d}.parquet"


def transformed_csv_path(year: int, month: int) -> Path:
    return PROCESSED_DIR / f"yellow_tripdata_{year}-{month:02d}.clean.csv"

