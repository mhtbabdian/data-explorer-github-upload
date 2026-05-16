# Interview Guide

Use this guide to explain the project to someone with no technical background.

## 30 Second Summary

I built a data product around New York City taxi trip data. The project downloads public taxi files, checks and cleans bad records, stores the clean data in PostgreSQL, exposes safe search APIs with FastAPI, and gives users a React web app where they can filter trips, inspect one trip, and view summary charts.

## Step By Step Story

### 1. Public Data Comes In

The source data is a monthly Parquet file from the NYC Taxi and Limousine Commission.

Parquet is a file format made for large tables. It is better than CSV for big data because it stores columns efficiently.

The file has rows like:

```text
pickup time, dropoff time, pickup location, dropoff location, fare, distance, passengers
```

### 2. The Downloader Saves The Raw File

`data_pipeline/download.py` downloads the file and saves it under `data/raw`.

It skips the download if the file already exists. That matters because these files are large.

It also writes a checksum. A checksum is like a fingerprint for a file. It helps prove the file did not change accidentally.

### 3. The Transformer Cleans The Data

`data_pipeline/transform.py` reads the raw Parquet file.

It renames confusing source names into clearer names:

```text
tpep_pickup_datetime -> pickup_at
PULocationID -> pickup_location_id
DOLocationID -> dropoff_location_id
```

It also calculates useful new fields:

```text
trip_duration_seconds
average_speed_mph
is_airport_trip
is_suspicious
```

### 4. Bad Rows Are Rejected

`data_pipeline/quality_checks.py` defines rules for bad data.

For example, a trip is rejected if:

```text
dropoff is before pickup
duration is less than 1 minute
duration is more than 24 hours
distance is negative
pickup location is missing
```

This is important because real-world data is messy. A good data engineer does not blindly trust source data.

### 5. Suspicious Rows Are Kept But Flagged

Some rows are odd but still useful. For example:

```text
0 passengers
0 fare
0 distance
very high total amount
```

The project keeps those rows but marks them with `is_suspicious = true`.

That means analysts can decide whether to include or exclude them later.

### 6. PostgreSQL Stores The Clean Data

The database has one main table:

```text
fact_taxi_trip
```

This table stores the cleaned trip records.

It also has smaller lookup tables:

```text
dim_taxi_zone
dim_payment_type
dim_rate_code
dim_vendor
```

These make the data easier to understand. Instead of showing payment code `1`, the app can show `Credit card`.

### 7. Import Logs Make The Pipeline Auditable

Every import gets a row in:

```text
import_batches
```

That table answers:

```text
What file did we import?
When did it start?
Did it succeed?
How many rows were read?
How many were loaded?
How many were rejected?
```

This is useful in interviews because it shows operational thinking.

### 8. Indexes Make Search Fast

The database has indexes on fields users filter by:

```text
pickup_date
pickup_location_id + pickup_date
dropoff_location_id + pickup_date
payment_type_id + pickup_date
total_amount
```

An index is like the index in the back of a book. PostgreSQL can find matching rows faster instead of reading the whole table.

### 9. Materialized Views Make Statistics Fast

The project creates summary tables called materialized views.

Example:

```text
mv_daily_zone_summary
```

This precomputes daily trip counts by pickup zone.

The frontend can load statistics quickly because PostgreSQL does not have to recalculate everything from scratch every time.

### 10. FastAPI Exposes Safe Endpoints

The backend has endpoints like:

```text
GET /health
GET /api/search
GET /api/records/{id}
GET /api/statistics/summary
```

The frontend sends filter values like dates and boroughs.

The backend validates those values with Pydantic.

Then it sends parameterized SQL to PostgreSQL.

### 11. Users Cannot Run Arbitrary SQL

This is a security point.

The app does not accept SQL from users.

Users can only choose approved filters:

```text
date range
borough
zone
payment type
fare range
distance range
passenger range
```

Even sorting is controlled by a whitelist.

### 12. React Provides The Web Interface

The frontend has three main pages:

```text
/search
/records/:id
/statistics
```

The search page lets users filter trips and page through results.

The detail page shows one trip.

The statistics page shows totals, averages, top zones, and a daily chart.

### 13. Docker Runs The System

Docker Compose defines services:

```text
postgres
backend
frontend
reverse-proxy
```

This makes the project easier to run on another machine because each service has its own container.

### 14. Caddy Handles HTTPS In Production

Caddy is the reverse proxy.

It receives public web traffic on ports 80 and 443.

It forwards API requests to the backend and normal page requests to the frontend.

PostgreSQL is not exposed to the public internet.

### 15. Backups Protect The Database

`infra/backup/postgres_backup.sh` creates a compressed PostgreSQL dump.

A backup matters because production systems must be recoverable.

## How To Explain Important Files

### `docker-compose.yml`

This file describes the services that make up the app.

`postgres` is the database.

`backend` is the FastAPI server.

`frontend` is the React app served by Nginx.

`reverse-proxy` is Caddy for production HTTPS.

### `sql/01_schema.sql`

This file creates the database tables.

Tables are like spreadsheets inside the database.

`fact_taxi_trip` is the big table with taxi trips.

`dim_taxi_zone` and the other dimension tables make numeric codes readable.

### `sql/02_indexes.sql`

This file creates indexes.

Indexes make common searches faster.

### `sql/03_views.sql`

This file creates materialized views.

Materialized views are saved query results that help dashboards load faster.

### `data_pipeline/etl.py`

This is the main ETL command.

ETL means:

```text
Extract: get the data
Transform: clean and reshape it
Load: put it into the database
```

### `backend/app/main.py`

This creates the FastAPI application.

It also connects route files like search, records, lookups, and statistics.

### `backend/app/schemas/search.py`

This defines the allowed search inputs and output shape.

It prevents invalid requests, like a `date_to` before `date_from`.

### `backend/app/queries/search.py`

This builds the search SQL safely.

It uses bound parameters for user values.

It uses a whitelist for sort options.

### `frontend/src/pages/SearchPage.tsx`

This is the main search screen.

It keeps track of filters, calls the API, and displays results.

### `frontend/src/components/SearchFilters.tsx`

This displays the filter form.

It lets users choose date range, boroughs, zones, payment type, fares, distances, and sorting.

### `frontend/src/components/ResultsTable.tsx`

This displays matching trips in a table.

Each row has a link to the detail page.

## Interview Talking Points

Say this:

```text
I chose NYC taxi data because it is public, large, realistic, and messy enough to show data engineering judgment.
```

Say this:

```text
I separated the system into ETL, database, API, and frontend so each layer has one clear responsibility.
```

Say this:

```text
I did not allow arbitrary SQL from the UI. The API only accepts validated filters and uses parameterized queries.
```

Say this:

```text
I added import batch logging and data quality issue tracking so the pipeline is auditable.
```

Say this:

```text
I indexed the database around the filters the product actually supports, like date and zone.
```

Say this:

```text
I kept PostgreSQL private inside Docker networking and exposed only the web reverse proxy.
```

## What To Demo First

1. Show the README and architecture diagram.
2. Run the Docker stack.
3. Run one ETL import.
4. Show row counts in PostgreSQL.
5. Open the search page.
6. Filter by date and borough.
7. Open one trip detail page.
8. Show the statistics page.
9. Show the API docs at `/docs`.
10. Explain the data quality checks.

