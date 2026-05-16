"""initial schema

Revision ID: 20260512_0001
Revises:
Create Date: 2026-05-12
"""

from pathlib import Path

from alembic import op

revision = "20260512_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    root = Path(__file__).resolve().parents[3]
    for filename in ["sql/01_schema.sql", "sql/02_indexes.sql", "sql/03_views.sql", "sql/04_permissions.sql"]:
        op.execute((root / filename).read_text(encoding="utf-8"))


def downgrade() -> None:
    op.execute("DROP MATERIALIZED VIEW IF EXISTS mv_payment_type_summary")
    op.execute("DROP MATERIALIZED VIEW IF EXISTS mv_daily_zone_summary")
    op.execute("DROP TABLE IF EXISTS fact_taxi_trip")
    op.execute("DROP TABLE IF EXISTS staging.yellow_taxi_trips")
    op.execute("DROP TABLE IF EXISTS dim_taxi_zone")
    op.execute("DROP TABLE IF EXISTS dim_payment_type")
    op.execute("DROP TABLE IF EXISTS dim_rate_code")
    op.execute("DROP TABLE IF EXISTS dim_vendor")
    op.execute("DROP TABLE IF EXISTS data_quality_issues")
    op.execute("DROP TABLE IF EXISTS import_batches")
    op.execute("DROP SCHEMA IF EXISTS staging")

