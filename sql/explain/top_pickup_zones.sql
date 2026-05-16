EXPLAIN ANALYZE
SELECT
    z.borough,
    z.zone,
    SUM(s.trip_count) AS trips
FROM mv_daily_zone_summary s
JOIN dim_taxi_zone z ON z.location_id = s.pickup_location_id
WHERE s.pickup_date >= DATE '2024-01-01'
  AND s.pickup_date < DATE '2024-02-01'
GROUP BY z.borough, z.zone
ORDER BY trips DESC
LIMIT 10;

