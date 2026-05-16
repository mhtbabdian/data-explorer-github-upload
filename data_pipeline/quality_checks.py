import polars as pl


def add_quality_columns(frame: pl.DataFrame) -> pl.DataFrame:
    duration_seconds = (pl.col("dropoff_at") - pl.col("pickup_at")).dt.total_seconds()

    has_invalid_duration = (
        pl.col("pickup_at").is_null()
        | pl.col("dropoff_at").is_null()
        | (pl.col("dropoff_at") < pl.col("pickup_at")).fill_null(False)
        | (duration_seconds < 60).fill_null(False)
        | (duration_seconds > 24 * 60 * 60).fill_null(False)
    )
    has_invalid_distance = (pl.col("trip_distance") < 0).fill_null(False)
    has_missing_location = pl.col("pickup_location_id").is_null() | pl.col("dropoff_location_id").is_null()
    has_suspicious_values = (
        pl.col("passenger_count").is_null()
        | (pl.col("passenger_count") == 0).fill_null(False)
        | (pl.col("trip_distance") == 0).fill_null(False)
        | (pl.col("fare_amount") == 0).fill_null(False)
        | (pl.col("total_amount") > 500).fill_null(False)
        | pl.col("payment_type_id").is_null()
    )

    return frame.with_columns(
        duration_seconds.alias("trip_duration_seconds"),
        (has_invalid_duration | has_invalid_distance | has_missing_location).alias("is_rejected"),
        has_suspicious_values.alias("is_suspicious"),
    )


def rejection_summary(frame: pl.DataFrame) -> dict[str, int]:
    checks = {
        "missing pickup timestamp": pl.col("pickup_at").is_null(),
        "missing dropoff timestamp": pl.col("dropoff_at").is_null(),
        "dropoff before pickup": (pl.col("dropoff_at") < pl.col("pickup_at")).fill_null(False),
        "duration under 1 minute": (pl.col("trip_duration_seconds") < 60).fill_null(False),
        "duration over 24 hours": (pl.col("trip_duration_seconds") > 24 * 60 * 60).fill_null(False),
        "negative trip distance": (pl.col("trip_distance") < 0).fill_null(False),
        "missing pickup location": pl.col("pickup_location_id").is_null(),
        "missing dropoff location": pl.col("dropoff_location_id").is_null(),
    }
    summary: dict[str, int] = {}
    for reason, expression in checks.items():
        count = frame.filter(expression).height
        if count:
            summary[reason] = count
    return summary
