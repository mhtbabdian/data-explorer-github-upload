# Performance

The database has indexes for the filters used by the API:

- pickup date
- pickup zone plus date
- dropoff zone plus date
- payment type plus date
- total amount

After data is loaded, run:

```sql
ANALYZE fact_taxi_trip;
ANALYZE dim_taxi_zone;
```

Then capture real numbers with:

```bash
docker compose exec postgres psql -U data_explorer_owner -d data_explorer -f /docker-entrypoint-initdb.d/explain/search_by_zone_and_date.sql
```

Paste the measured `EXPLAIN ANALYZE` output into this document before presenting the project.

