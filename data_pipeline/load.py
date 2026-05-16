from pathlib import Path

import psycopg

from data_pipeline.config import DatabaseConfig

STAGING_COLUMNS = [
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


def connect():
    return psycopg.connect(DatabaseConfig().url)


def start_batch(year: int, month: int, source_url: str, source_file: Path) -> int:
    with connect() as conn:
        row = conn.execute(
            """
            INSERT INTO import_batches (
                dataset_name, source_url, source_file, source_year, source_month, status
            )
            VALUES ('nyc_tlc_yellow_taxi', %s, %s, %s, %s, 'running')
            RETURNING id
            """,
            (source_url, str(source_file), year, month),
        ).fetchone()
        return int(row[0])


def mark_batch_success(batch_id: int, rows_read: int, rows_loaded: int, rows_rejected: int) -> None:
    with connect() as conn:
        conn.execute(
            """
            UPDATE import_batches
            SET status = 'success',
                rows_read = %s,
                rows_loaded = %s,
                rows_rejected = %s,
                finished_at = now()
            WHERE id = %s
            """,
            (rows_read, rows_loaded, rows_rejected, batch_id),
        )


def mark_batch_failure(batch_id: int, message: str) -> None:
    with connect() as conn:
        conn.execute(
            """
            UPDATE import_batches
            SET status = 'failed', error_message = %s, finished_at = now()
            WHERE id = %s
            """,
            (message[:2000], batch_id),
        )


def load_quality_issues(batch_id: int, summary: dict[str, int]) -> None:
    with connect() as conn:
        for reason, row_count in summary.items():
            if reason.startswith("rows_"):
                continue
            conn.execute(
                """
                INSERT INTO data_quality_issues (import_batch_id, reason, row_count)
                VALUES (%s, %s, %s)
                """,
                (batch_id, reason, row_count),
            )


def load_taxi_zones(csv_path: Path) -> None:
    with connect() as conn:
        conn.execute(
            """
            CREATE TEMP TABLE tmp_taxi_zone (
                location_id INT,
                borough TEXT,
                zone TEXT,
                service_zone TEXT
            ) ON COMMIT DROP
            """
        )
        with csv_path.open("r", encoding="utf-8") as file:
            with conn.cursor().copy(
                """
                COPY tmp_taxi_zone (location_id, borough, zone, service_zone)
                FROM STDIN WITH (FORMAT CSV, HEADER true)
                """
            ) as copy:
                for line in file:
                    copy.write(line)
        conn.execute(
            """
            INSERT INTO dim_taxi_zone (location_id, borough, zone, service_zone)
            SELECT location_id, borough, zone, service_zone
            FROM tmp_taxi_zone
            ON CONFLICT (location_id) DO UPDATE
            SET borough = EXCLUDED.borough,
                zone = EXCLUDED.zone,
                service_zone = EXCLUDED.service_zone
            """
        )


def load_clean_trips(batch_id: int, csv_path: Path) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM staging.yellow_taxi_trips WHERE import_batch_id = %s", (batch_id,))
        with csv_path.open("r", encoding="utf-8") as file:
            with conn.cursor().copy(
                f"""
                COPY staging.yellow_taxi_trips (
                    {", ".join(["import_batch_id", *STAGING_COLUMNS])}
                )
                FROM STDIN WITH (FORMAT CSV, HEADER true)
                """
            ) as copy:
                header = file.readline()
                copy.write("import_batch_id," + header)
                for line in file:
                    copy.write(f"{batch_id}," + line)

        conn.execute(
            """
            INSERT INTO fact_taxi_trip (
                import_batch_id,
                vendor_id,
                pickup_at,
                dropoff_at,
                pickup_date,
                pickup_year,
                pickup_month,
                pickup_hour,
                pickup_weekday,
                pickup_location_id,
                dropoff_location_id,
                rate_code_id,
                payment_type_id,
                passenger_count,
                trip_distance,
                trip_duration_seconds,
                average_speed_mph,
                fare_amount,
                extra,
                mta_tax,
                tip_amount,
                tolls_amount,
                improvement_surcharge,
                congestion_surcharge,
                airport_fee,
                total_amount,
                is_airport_trip,
                is_suspicious
            )
            SELECT
                import_batch_id,
                CASE WHEN vendor_id IN (1, 2) THEN vendor_id ELSE NULL END,
                pickup_at,
                dropoff_at,
                pickup_at::date,
                EXTRACT(YEAR FROM pickup_at)::smallint,
                EXTRACT(MONTH FROM pickup_at)::smallint,
                EXTRACT(HOUR FROM pickup_at)::smallint,
                EXTRACT(ISODOW FROM pickup_at)::smallint,
                pickup_location_id,
                dropoff_location_id,
                CASE WHEN rate_code_id IN (1, 2, 3, 4, 5, 6) THEN rate_code_id ELSE 99 END,
                CASE WHEN payment_type_id IN (1, 2, 3, 4, 5, 6) THEN payment_type_id ELSE 5 END,
                passenger_count,
                trip_distance,
                trip_duration_seconds,
                average_speed_mph,
                fare_amount,
                extra,
                mta_tax,
                tip_amount,
                tolls_amount,
                improvement_surcharge,
                congestion_surcharge,
                airport_fee,
                total_amount,
                is_airport_trip,
                is_suspicious
            FROM staging.yellow_taxi_trips
            WHERE import_batch_id = %s
            """,
            (batch_id,),
        )
        conn.execute("ANALYZE fact_taxi_trip")
        conn.execute("REFRESH MATERIALIZED VIEW mv_daily_zone_summary")
        conn.execute("REFRESH MATERIALIZED VIEW mv_payment_type_summary")
