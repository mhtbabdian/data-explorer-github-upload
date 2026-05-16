CREATE MATERIALIZED VIEW IF NOT EXISTS mv_daily_zone_summary AS
SELECT
    pickup_date,
    pickup_location_id,
    COUNT(*) AS trip_count,
    AVG(total_amount) AS avg_total_amount,
    AVG(trip_distance) AS avg_trip_distance,
    AVG(trip_duration_seconds) AS avg_duration_seconds
FROM fact_taxi_trip
GROUP BY pickup_date, pickup_location_id
WITH NO DATA;

CREATE UNIQUE INDEX IF NOT EXISTS idx_mv_daily_zone_summary_key
ON mv_daily_zone_summary (pickup_date, pickup_location_id);

CREATE MATERIALIZED VIEW IF NOT EXISTS mv_payment_type_summary AS
SELECT
    pickup_year,
    pickup_month,
    payment_type_id,
    COUNT(*) AS trip_count,
    AVG(total_amount) AS avg_total_amount,
    SUM(total_amount) AS total_revenue
FROM fact_taxi_trip
GROUP BY pickup_year, pickup_month, payment_type_id
WITH NO DATA;

CREATE UNIQUE INDEX IF NOT EXISTS idx_mv_payment_type_summary_key
ON mv_payment_type_summary (pickup_year, pickup_month, payment_type_id);

