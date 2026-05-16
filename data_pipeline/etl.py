import argparse
import sys

from data_pipeline.config import PROJECT_ROOT, trip_file_url
from data_pipeline.download import download_taxi_zone_lookup, download_trip_file
from data_pipeline.load import (
    load_clean_trips,
    load_quality_issues,
    load_taxi_zones,
    mark_batch_failure,
    mark_batch_success,
    start_batch,
)
from data_pipeline.logging_config import configure_logging
from data_pipeline.transform import transform_trip_file


def run_month(year: int, month: int, force_download: bool = False) -> None:
    logger = configure_logging()
    source_url = trip_file_url(year, month)
    batch_id = 0

    try:
        logger.info("Downloading taxi zone lookup")
        zone_path = download_taxi_zone_lookup(PROJECT_ROOT / "data" / "raw" / "taxi_zone_lookup.csv")
        load_taxi_zones(zone_path)

        logger.info("Downloading trip file for %s-%02d", year, month)
        trip_path = download_trip_file(year, month, force=force_download)

        batch_id = start_batch(year, month, source_url, trip_path)
        logger.info("Started import batch %s", batch_id)

        logger.info("Transforming %s", trip_path)
        clean_csv, summary = transform_trip_file(trip_path, year, month)

        logger.info("Loading cleaned trips into PostgreSQL")
        load_clean_trips(batch_id, clean_csv)
        load_quality_issues(batch_id, summary)
        mark_batch_success(batch_id, summary["rows_read"], summary["rows_loaded"], summary["rows_rejected"])

        logger.info("Import complete: %s", summary)
    except Exception as exc:
        logger.exception("Import failed")
        if batch_id:
            mark_batch_failure(batch_id, str(exc))
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import NYC TLC yellow taxi data.")
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--month", type=int, required=True)
    parser.add_argument("--force-download", action="store_true")
    args = parser.parse_args(argv)

    run_month(args.year, args.month, force_download=args.force_download)
    return 0


if __name__ == "__main__":
    sys.exit(main())

