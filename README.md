# Data Explorer

Data Explorer is a production-style data engineering portfolio project. It downloads NYC TLC Yellow Taxi trip records, cleans the data, loads it into PostgreSQL, exposes safe search and statistics APIs through FastAPI, and provides a React web UI for exploring trips.

## Why This Project Exists

The project shows an end-to-end data path:

```text
Public Parquet data
  -> repeatable ETL
  -> PostgreSQL model
  -> indexed queries
  -> FastAPI API
  -> React frontend
  -> Docker deployment
```

The important interview message is:

> I can turn a large public dataset into a reliable, searchable, documented data product.

## Dataset

Source: NYC Taxi and Limousine Commission Yellow Taxi Trip Record Data.

The ETL downloads monthly Parquet files from the public TLC CloudFront bucket, for example:

```text
https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet
```

It also loads the taxi zone lookup CSV.

## Features

- repeatable monthly ETL
- batch-wise Parquet transformation to keep memory usage predictable on small servers
- data validation and rejection tracking
- PostgreSQL staging and cleaned fact table
- dimension tables for zones, vendors, rate codes, and payment types
- indexes for common search filters
- materialized views for summary statistics
- FastAPI backend with OpenAPI docs
- safe parameterized SQL queries
- React search page with filters and pagination
- trip detail page
- statistics page
- Docker Compose deployment
- Caddy reverse proxy config
- PostgreSQL backup script

## Local Setup

Install Docker and the Compose plugin first. On this server, the production
stack is already managed through Docker Compose.

Copy the example environment file:

```bash
cp .env.example .env
```

Start the stack:

```bash
docker compose up -d --build
```

Run the January 2024 import:

```bash
docker compose run --rm backend python -m data_pipeline.etl --year 2024 --month 1
```

Open the local app:

```text
http://SERVER_IP
```

Open the API docs:

```text
http://SERVER_IP/docs
```

The production deployment is protected by a Bearer token. The public UI loads,
but API queries require the token. Requests must include:

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" http://SERVER_IP/health
```

## Useful Commands

Check the database tables:

```bash
docker compose exec postgres psql -U data_explorer_owner -d data_explorer -c "\dt"
```

Search through the API:

```bash
curl "http://localhost:8000/api/search?date_from=2024-01-01&date_to=2024-01-31&page=1&page_size=50"
```

Import another month:

```bash
docker compose run --rm backend python -m data_pipeline.etl --year 2024 --month 2
```

Back up the database:

```bash
bash infra/backup/postgres_backup.sh
```

## Data Cleaning Rules

The ETL rejects rows when:

- pickup time is missing
- dropoff time is missing
- dropoff is before pickup
- trip duration is under 1 minute
- trip duration is over 24 hours
- trip distance is negative
- pickup location is missing
- dropoff location is missing

The ETL keeps but flags suspicious rows when:

- passenger count is missing
- passenger count is zero
- trip distance is zero
- fare amount is zero
- total amount is unusually high
- payment type is missing

## API Safety

The frontend never sends SQL. It sends filter values. The backend validates those values with Pydantic and sends parameterized SQL to PostgreSQL.

Sort fields are whitelisted:

- `pickup_at_desc`
- `pickup_at_asc`
- `fare_desc`
- `distance_desc`

## Production Deployment

Set `PUBLIC_SITE_URL`, `SITE_BEARER_TOKEN`, database credentials, and CORS
origins in `.env`.

Start production services:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

Only the reverse proxy should expose port `80` when serving directly by IP address. PostgreSQL, the backend, and the frontend stay inside the Docker network.

Current public routes:

- `https://data-explorer.abdian.de/` - React UI
- `https://data-explorer.abdian.de/health` - token-protected API health
- `https://data-explorer.abdian.de/api/search` - token-protected search API

Useful production checks:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml ps
docker compose -f docker-compose.yml -f docker-compose.prod.yml logs --tail=100 reverse-proxy
TOKEN="$(docker compose -f docker-compose.yml -f docker-compose.prod.yml exec -T reverse-proxy printenv SITE_BEARER_TOKEN)"
curl -H "Authorization: Bearer $TOKEN" https://data-explorer.abdian.de/health
curl -H "Authorization: Bearer $TOKEN" https://data-explorer.abdian.de/api/statistics/summary
```

## Verification

Backend tests and linting:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec backend pytest -q
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec backend ruff check backend data_pipeline
```

Frontend build:

```bash
docker build -f frontend/Dockerfile frontend
```

The frontend uses `package-lock.json` and `npm ci` for reproducible production
builds.

## Documentation

More details are in:

- `docs/architecture.md`
- `docs/data_model.md`
- `docs/api.md`
- `docs/performance.md`
- `docs/operations.md`
- `docs/interview_guide.md`

## Known Limitations

- Performance numbers should be filled in after importing real data.
- The first version imports monthly files manually from the command line.
- Rate limiting is not included yet.

## Future Improvements

- scheduled monthly imports
- Redis caching for expensive statistics
- dashboard screenshots in the README
- pg_stat_statements monitoring
- CI pipeline for tests and linting
