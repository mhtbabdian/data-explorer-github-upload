CREATE SCHEMA IF NOT EXISTS staging;

CREATE TABLE IF NOT EXISTS import_batches (
    id BIGSERIAL PRIMARY KEY,
    dataset_name TEXT NOT NULL,
    source_url TEXT NOT NULL,
    source_file TEXT NOT NULL,
    source_year INT NOT NULL,
    source_month INT NOT NULL,
    status TEXT NOT NULL,
    rows_read BIGINT DEFAULT 0,
    rows_loaded BIGINT DEFAULT 0,
    rows_rejected BIGINT DEFAULT 0,
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS data_quality_issues (
    id BIGSERIAL PRIMARY KEY,
    import_batch_id BIGINT REFERENCES import_batches(id),
    reason TEXT NOT NULL,
    row_count BIGINT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS dim_vendor (
    id SMALLINT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_rate_code (
    id SMALLINT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_payment_type (
    id SMALLINT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_taxi_zone (
    location_id INT PRIMARY KEY,
    borough TEXT NOT NULL,
    zone TEXT NOT NULL,
    service_zone TEXT
);

CREATE TABLE IF NOT EXISTS staging.yellow_taxi_trips (
    import_batch_id BIGINT NOT NULL REFERENCES import_batches(id),
    vendor_id SMALLINT,
    pickup_at TIMESTAMPTZ,
    dropoff_at TIMESTAMPTZ,
    passenger_count SMALLINT,
    trip_distance NUMERIC(8, 2),
    rate_code_id SMALLINT,
    pickup_location_id INT,
    dropoff_location_id INT,
    payment_type_id SMALLINT,
    fare_amount NUMERIC(10, 2),
    extra NUMERIC(10, 2),
    mta_tax NUMERIC(10, 2),
    tip_amount NUMERIC(10, 2),
    tolls_amount NUMERIC(10, 2),
    improvement_surcharge NUMERIC(10, 2),
    total_amount NUMERIC(10, 2),
    congestion_surcharge NUMERIC(10, 2),
    airport_fee NUMERIC(10, 2),
    trip_duration_seconds INT,
    average_speed_mph NUMERIC(8, 2),
    is_airport_trip BOOLEAN,
    is_suspicious BOOLEAN
);

CREATE TABLE IF NOT EXISTS fact_taxi_trip (
    id BIGSERIAL PRIMARY KEY,
    import_batch_id BIGINT NOT NULL REFERENCES import_batches(id),
    vendor_id SMALLINT REFERENCES dim_vendor(id),
    pickup_at TIMESTAMPTZ NOT NULL,
    dropoff_at TIMESTAMPTZ NOT NULL,
    pickup_date DATE NOT NULL,
    pickup_year SMALLINT NOT NULL,
    pickup_month SMALLINT NOT NULL,
    pickup_hour SMALLINT NOT NULL,
    pickup_weekday SMALLINT NOT NULL,
    pickup_location_id INT NOT NULL REFERENCES dim_taxi_zone(location_id),
    dropoff_location_id INT NOT NULL REFERENCES dim_taxi_zone(location_id),
    rate_code_id SMALLINT REFERENCES dim_rate_code(id),
    payment_type_id SMALLINT REFERENCES dim_payment_type(id),
    passenger_count SMALLINT,
    trip_distance NUMERIC(8, 2),
    trip_duration_seconds INT,
    average_speed_mph NUMERIC(8, 2),
    fare_amount NUMERIC(10, 2),
    extra NUMERIC(10, 2),
    mta_tax NUMERIC(10, 2),
    tip_amount NUMERIC(10, 2),
    tolls_amount NUMERIC(10, 2),
    improvement_surcharge NUMERIC(10, 2),
    congestion_surcharge NUMERIC(10, 2),
    airport_fee NUMERIC(10, 2),
    total_amount NUMERIC(10, 2),
    is_airport_trip BOOLEAN NOT NULL DEFAULT false,
    is_suspicious BOOLEAN NOT NULL DEFAULT false
);

INSERT INTO dim_vendor (id, name) VALUES
  (1, 'Creative Mobile Technologies'),
  (2, 'VeriFone')
ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name;

INSERT INTO dim_rate_code (id, name) VALUES
  (1, 'Standard rate'),
  (2, 'JFK'),
  (3, 'Newark'),
  (4, 'Nassau or Westchester'),
  (5, 'Negotiated fare'),
  (6, 'Group ride'),
  (99, 'Unknown')
ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name;

INSERT INTO dim_payment_type (id, name) VALUES
  (1, 'Credit card'),
  (2, 'Cash'),
  (3, 'No charge'),
  (4, 'Dispute'),
  (5, 'Unknown'),
  (6, 'Voided trip')
ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name;
