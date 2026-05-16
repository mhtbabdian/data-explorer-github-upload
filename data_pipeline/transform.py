from datetime import datetime
from pathlib import Path

import polars as pl
import pyarrow.parquet as pq

from data_pipeline.config import transformed_csv_path
from data_pipeline.quality_checks import add_quality_columns, rejection_summary

SOURCE_COLUMNS = {
    "VendorID": "vendor_id",
    "tpep_pickup_datetime": "pickup_at",
    "tpep_dropoff_datetime": "dropoff_at",
    "passenger_count": "passenger_count",
    "trip_distance": "trip_distance",
    "RatecodeID": "rate_code_id",
    "PULocationID": "pickup_location_id",
    "DOLocationID": "dropoff_location_id",
    "payment_type": "payment_type_id",
    "fare_amount": "fare_amount",
    "extra": "extra",
    "mta_tax": "mta_tax",
    "tip_amount": "tip_amount",
    "tolls_amount": "tolls_amount",
    "improvement_surcharge": "improvement_surcharge",
    "total_amount": "total_amount",
    "congestion_surcharge": "congestion_surcharge",
    "Airport_fee": "airport_fee",
}

FINAL_COLUMNS = [
    "vendor_id",
    "pickup_at",
    "dropoff_at",
    "passenger_count",
    "trip_distance",
    "rate_code_id",
    "pickup_location_id",
    "dropoff_location_id",
    "payment_type_id",
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "airport_fee",
    "trip_duration_seconds",
    "average_speed_mph",
    "is_airport_trip",
    "is_suspicious",
]

DEDUPE_COLUMNS = ["pickup_at", "dropoff_at", "pickup_location_id", "dropoff_location_id", "total_amount"]
BATCH_SIZE = 100_000
MAX_REASONABLE_SPEED_MPH = 200
SUSPICIOUS_SPEED_MPH = 100


def _month_window(year: int, month: int) -> tuple[datetime, datetime]:
    start = datetime(year, month, 1)
    if month == 12:
        return start, datetime(year + 1, 1, 1)
    return start, datetime(year, month + 1, 1)


def _normalize_source_columns(frame: pl.DataFrame) -> pl.DataFrame:
    present_columns = {
        source_name: target_name for source_name, target_name in SOURCE_COLUMNS.items() if source_name in frame.columns
    }
    frame = frame.select(list(present_columns.keys())).rename(present_columns)

    for column in SOURCE_COLUMNS.values():
        if column not in frame.columns:
            frame = frame.with_columns(pl.lit(None).alias(column))

    frame = frame.with_columns(
        pl.col("pickup_at").cast(pl.Datetime, strict=False),
        pl.col("dropoff_at").cast(pl.Datetime, strict=False),
        pl.col("vendor_id").cast(pl.Int16, strict=False),
        pl.col("passenger_count").cast(pl.Int16, strict=False),
        pl.col("rate_code_id").cast(pl.Int16, strict=False),
        pl.col("pickup_location_id").cast(pl.Int32, strict=False),
        pl.col("dropoff_location_id").cast(pl.Int32, strict=False),
        pl.col("payment_type_id").cast(pl.Int16, strict=False),
    )
    return frame


def _clean_frame(frame: pl.DataFrame, target_start: datetime, target_end: datetime) -> tuple[pl.DataFrame, dict[str, int]]:
    frame = add_quality_columns(frame)
    outside_source_month = ((pl.col("pickup_at") < target_start) | (pl.col("pickup_at") >= target_end)).fill_null(False)
    frame = frame.with_columns(
        (pl.col("is_rejected") | outside_source_month).alias("is_rejected"),
        outside_source_month.alias("_outside_source_month"),
    )
    summary = rejection_summary(frame)
    outside_count = frame.filter(pl.col("_outside_source_month")).height
    if outside_count:
        summary["pickup outside source month"] = outside_count

    average_speed = (pl.col("trip_distance") / (pl.col("trip_duration_seconds") / 3600)).round(2)
    clean = frame.filter(~pl.col("is_rejected")).with_columns(
        average_speed.alias("_average_speed_mph"),
        pl.col("pickup_location_id").is_in([1, 132, 138]).alias("is_airport_trip"),
    )
    clean = clean.with_columns(
        pl.when(pl.col("_average_speed_mph").is_between(0, MAX_REASONABLE_SPEED_MPH))
        .then(pl.col("_average_speed_mph"))
        .otherwise(None)
        .alias("average_speed_mph"),
        (pl.col("is_suspicious") | (pl.col("_average_speed_mph") > SUSPICIOUS_SPEED_MPH).fill_null(False)).alias(
            "is_suspicious"
        ),
    ).drop("_average_speed_mph")

    clean = clean.unique(subset=DEDUPE_COLUMNS).with_columns(pl.struct(DEDUPE_COLUMNS).hash(seed=0).alias("_dedupe_key"))
    return clean, summary


def _drop_seen_rows(frame: pl.DataFrame, seen_keys: set[int]) -> pl.DataFrame:
    if frame.is_empty():
        return frame

    keep_mask = []
    for key in frame["_dedupe_key"].to_list():
        if key in seen_keys:
            keep_mask.append(False)
            continue
        seen_keys.add(key)
        keep_mask.append(True)

    return frame.filter(pl.Series(keep_mask)).drop("_dedupe_key")


def transform_trip_file(source: Path, year: int, month: int) -> tuple[Path, dict[str, int]]:
    destination = transformed_csv_path(year, month)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        destination.unlink()

    parquet_file = pq.ParquetFile(source)
    source_columns = [column for column in SOURCE_COLUMNS if column in parquet_file.schema_arrow.names]
    summary: dict[str, int] = {"rows_read": 0, "rows_loaded": 0, "rows_rejected": 0}
    seen_keys: set[int] = set()
    include_header = True
    target_start, target_end = _month_window(year, month)

    for batch in parquet_file.iter_batches(batch_size=BATCH_SIZE, columns=source_columns):
        frame = _normalize_source_columns(pl.from_arrow(batch))
        summary["rows_read"] += frame.height

        clean, batch_summary = _clean_frame(frame, target_start, target_end)
        for reason, count in batch_summary.items():
            summary[reason] = summary.get(reason, 0) + count

        clean = _drop_seen_rows(clean, seen_keys)
        summary["rows_loaded"] += clean.height

        if clean.is_empty():
            continue

        with destination.open("ab") as file:
            clean.select(FINAL_COLUMNS).write_csv(file, include_header=include_header)
        include_header = False

    summary["rows_rejected"] = summary["rows_read"] - summary["rows_loaded"]
    if not destination.exists():
        destination.write_text(",".join(FINAL_COLUMNS) + "\n", encoding="utf-8")
    return destination, summary
