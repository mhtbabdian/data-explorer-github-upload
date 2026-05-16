# Operations

Start the local stack:

```bash
docker compose up -d
```

Run one month of ETL:

```bash
docker compose run --rm backend python -m data_pipeline.etl --year 2024 --month 1
```

View logs:

```bash
docker compose logs -f backend
docker compose logs -f postgres
```

Back up PostgreSQL:

```bash
bash infra/backup/postgres_backup.sh
```

Restore test:

```bash
gunzip -c backups/postgres/YOUR_BACKUP.sql.gz | docker compose exec -T postgres psql -U data_explorer_owner -d data_explorer
```

