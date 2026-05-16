from pathlib import Path
import hashlib

import requests

from data_pipeline.config import TAXI_ZONE_LOOKUP_URL, raw_trip_path, trip_file_url


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_file(url: str, destination: Path, force: bool = False) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    checksum_path = destination.with_suffix(destination.suffix + ".sha256")

    if destination.exists() and not force:
        return destination

    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        with destination.open("wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    file.write(chunk)

    checksum_path.write_text(f"{sha256_file(destination)}  {destination.name}\n", encoding="utf-8")
    return destination


def download_trip_file(year: int, month: int, force: bool = False) -> Path:
    return download_file(trip_file_url(year, month), raw_trip_path(year, month), force=force)


def download_taxi_zone_lookup(destination: Path, force: bool = False) -> Path:
    return download_file(TAXI_ZONE_LOOKUP_URL, destination, force=force)

