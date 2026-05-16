# Architecture

Data Explorer turns public NYC TLC taxi files into a searchable web application.

```text
NYC TLC Parquet files
  -> Python ETL pipeline
  -> PostgreSQL staging tables
  -> cleaned fact and dimension tables
  -> indexed SQL queries
  -> FastAPI backend
  -> React frontend
```

The frontend never talks directly to PostgreSQL. It sends filter values to FastAPI. FastAPI validates the values, chooses a safe prepared query, and sends parameterized SQL to PostgreSQL.

