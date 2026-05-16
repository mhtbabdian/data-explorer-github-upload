EXPLAIN ANALYZE
SELECT
    t.id,
    t.pickup_at,
    pz.zone AS pickup_zone,
    dz.zone AS dropoff_zone,
    t.total_amount
FROM fact_taxi_trip t
JOIN dim_taxi_zone pz ON pz.location_id = t.pickup_location_id
JOIN dim_taxi_zone dz ON dz.location_id = t.dropoff_location_id
WHERE t.pickup_date >= DATE '2024-01-01'
  AND t.pickup_date < DATE '2024-02-01'
  AND pz.borough = 'Manhattan'
ORDER BY t.pickup_at DESC
LIMIT 50 OFFSET 0;

