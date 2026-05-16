# Data Model

The main table is `fact_taxi_trip`. It has one row per cleaned taxi trip.

Dimension tables make numeric codes readable:

- `dim_taxi_zone` turns location IDs into borough and zone names.
- `dim_payment_type` turns payment codes into labels like credit card or cash.
- `dim_rate_code` turns rate codes into labels like standard rate or JFK.
- `dim_vendor` stores the taxi technology provider.

`import_batches` records each ETL run. `data_quality_issues` records rejected row counts and reasons.

