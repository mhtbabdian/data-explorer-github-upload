CREATE INDEX IF NOT EXISTS idx_fact_trip_pickup_at
ON fact_taxi_trip (pickup_at);

CREATE INDEX IF NOT EXISTS idx_fact_trip_pickup_date
ON fact_taxi_trip (pickup_date);

CREATE INDEX IF NOT EXISTS idx_fact_trip_pickup_zone_date
ON fact_taxi_trip (pickup_location_id, pickup_date);

CREATE INDEX IF NOT EXISTS idx_fact_trip_dropoff_zone_date
ON fact_taxi_trip (dropoff_location_id, pickup_date);

CREATE INDEX IF NOT EXISTS idx_fact_trip_payment_date
ON fact_taxi_trip (payment_type_id, pickup_date);

CREATE INDEX IF NOT EXISTS idx_fact_trip_total_amount
ON fact_taxi_trip (total_amount);

CREATE INDEX IF NOT EXISTS idx_zone_borough_zone
ON dim_taxi_zone (borough, zone);

CREATE INDEX IF NOT EXISTS idx_zone_search
ON dim_taxi_zone
USING gin (to_tsvector('english', borough || ' ' || zone));

