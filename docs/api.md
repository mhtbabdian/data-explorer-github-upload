# API

Important endpoints:

- `GET /health`
- `GET /api/search`
- `GET /api/records/{id}`
- `GET /api/lookups/zones`
- `GET /api/lookups/payment-types`
- `GET /api/statistics/summary`
- `GET /api/statistics/top-zones`
- `GET /api/statistics/daily-trends`

Example search:

```bash
curl "http://localhost:8000/api/search?date_from=2024-01-01&date_to=2024-01-31&pickup_borough=Manhattan&page=1&page_size=50"
```

The API accepts filters, not raw SQL. Sort values are whitelisted.

