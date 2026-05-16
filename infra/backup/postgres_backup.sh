#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/srv/data-explorer"
BACKUP_DIR="${PROJECT_DIR}/backups/postgres"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"

mkdir -p "${BACKUP_DIR}"
cd "${PROJECT_DIR}"

if [ -f .env ]; then
  set -a
  . ./.env
  set +a
fi

docker compose exec -T postgres pg_dump -U "${POSTGRES_OWNER_USER:-data_explorer_owner}" "${POSTGRES_DB:-data_explorer}" \
  | gzip > "${BACKUP_DIR}/data_explorer_${STAMP}.sql.gz"

find "${BACKUP_DIR}" -type f -name "*.sql.gz" -mtime +14 -delete
