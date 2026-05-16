# Verzeichnisstruktur

Stand: 2026-05-13

Dieses Dokument gibt eine Orientierung im Projekt `/srv/data-explorer`. Es beschreibt, welche Teile fuer App, Datenpipeline, Betrieb, Reverse Proxy und Bewerbungsseite relevant sind.

## Schnellueberblick

```text
/srv/data-explorer
├── backend/              FastAPI-Backend und API-Queries
├── data_pipeline/        Download, Transformation und Laden der Taxidaten
├── frontend/             React/Vite-Frontend fuer den Data Explorer
├── infra/                Reverse Proxy, Homepage, Systemd und Backups
├── sql/                  PostgreSQL-Schema, Views, Indexe und Rechte
├── docs/                 Projektdokumentation
├── data/                 Eingangs- und Verarbeitungsdaten
├── logs/                 Laufzeit- und ETL-Logs
├── backups/              Manuelle Backups alter Dateien und Datenbankbackups
├── docker-compose.yml    Basis-Stack
├── docker-compose.prod.yml
├── .env                  Produktive Secrets und Konfiguration
└── .env.example          Beispielkonfiguration ohne echte Secrets
```

## Wichtige Einstiegspunkte

- `README.md`: Projektidee, Setup, Features und wichtige Kommandos.
- `docker-compose.yml`: definiert PostgreSQL, Backend, Frontend und Reverse Proxy.
- `docker-compose.prod.yml`: ergaenzt die produktiven Ports `80` und `443`.
- `.env`: echte Serverkonfiguration und Tokens. Nicht oeffentlich teilen.
- `infra/caddy/Caddyfile`: Routing fuer Domains, Homepage, Data Explorer und API-Token-Schutz.
- `infra/homepage/index.html`: statische Bewerbungsseite.
- `frontend/src/App.tsx`: Haupteinstieg der React-App.
- `backend/app/main.py`: Haupteinstieg der FastAPI-App.

## Backend

```text
backend/
├── Dockerfile
├── requirements.txt
├── alembic.ini
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── app/
│   ├── main.py
│   ├── api/routes/
│   │   ├── health.py
│   │   ├── lookups.py
│   │   ├── records.py
│   │   ├── search.py
│   │   └── statistics.py
│   ├── core/config.py
│   ├── db/session.py
│   ├── queries/
│   │   ├── detail.py
│   │   ├── lookups.py
│   │   ├── search.py
│   │   └── statistics.py
│   └── schemas/
│       ├── common.py
│       ├── records.py
│       ├── search.py
│       └── statistics.py
└── tests/
    └── test_health.py
```

Aufgabe:

- Stellt die FastAPI-API bereit.
- Validiert Eingaben ueber Pydantic-Schemas.
- Fuehrt sichere, parametrisierte SQL-Queries aus.
- Liefert Suchergebnisse, Detaildaten, Lookup-Werte und Statistiken.

Typische Aenderungen:

- Neue API-Route: `backend/app/api/routes/`
- Neue Querylogik: `backend/app/queries/`
- Neue Response-/Request-Typen: `backend/app/schemas/`
- Konfiguration: `backend/app/core/config.py`

## Frontend

```text
frontend/
├── Dockerfile
├── index.html
├── nginx.conf
├── package.json
├── tsconfig.json
├── vite.config.ts
└── src/
    ├── App.tsx
    ├── main.tsx
    ├── styles.css
    ├── api/
    │   ├── client.ts
    │   └── types.ts
    ├── components/
    │   ├── ErrorState.tsx
    │   ├── LoadingState.tsx
    │   ├── Pagination.tsx
    │   ├── ResultsTable.tsx
    │   ├── SearchFilters.tsx
    │   └── StatCards.tsx
    └── pages/
        ├── DetailPage.tsx
        ├── SearchPage.tsx
        └── StatisticsPage.tsx
```

Aufgabe:

- React/Vite-App fuer den Data Explorer.
- UI ist sichtbar, API-Abfragen laufen nur mit Bearer Token.
- Token wird im Browser gespeichert und als `Authorization: Bearer ...` an die API geschickt.

Typische Aenderungen:

- Layout und globale Styles: `frontend/src/styles.css`
- Navigation und Token-Formular: `frontend/src/App.tsx`
- Suchseite: `frontend/src/pages/SearchPage.tsx`
- Statistikseite: `frontend/src/pages/StatisticsPage.tsx`
- Detailseite: `frontend/src/pages/DetailPage.tsx`
- API-Client: `frontend/src/api/client.ts`

## Datenpipeline

```text
data_pipeline/
├── config.py
├── download.py
├── etl.py
├── load.py
├── logging_config.py
├── quality_checks.py
├── requirements.txt
└── transform.py
```

Aufgabe:

- Laedt NYC Taxi-Daten.
- Transformiert und bereinigt Rohdaten.
- Prueft Datenqualitaet.
- Schreibt Daten in PostgreSQL.

Typische Aenderungen:

- Download-Quelle oder Zeitraum: `download.py`
- Transformationslogik: `transform.py`
- Qualitaetsregeln: `quality_checks.py`
- Ladeprozess: `load.py`
- Gesamtablauf: `etl.py`

## SQL und Datenbank

```text
sql/
├── 00_create_users.sh
├── 01_schema.sql
├── 02_indexes.sql
├── 03_views.sql
├── 04_permissions.sql
└── explain/
    ├── search_by_zone_and_date.sql
    └── top_pickup_zones.sql
```

Aufgabe:

- Erstellt Datenbanknutzer, Tabellen, Indexe, Views und Rechte.
- Die Dateien werden beim PostgreSQL-Containerstart als Init-Scripts eingebunden.

Wichtig:

- `01_schema.sql`: Tabellenstruktur.
- `02_indexes.sql`: Performance fuer Suchfilter.
- `03_views.sql`: Statistik-/Auswertungsviews.
- `04_permissions.sql`: Rechte fuer App- und Loader-Nutzer.

## Infrastruktur

```text
infra/
├── backup/
│   └── postgres_backup.sh
├── caddy/
│   ├── Caddyfile
│   └── Caddyfile.bak-*
├── homepage/
│   ├── index.html
│   ├── impressum.html
│   ├── styles.css
│   └── assets/
│       ├── favicon.svg
│       └── mahtab-abdian.webp
└── systemd/
    └── data-explorer.service
```

Aufgabe:

- Caddy routet zwischen Bewerbungsseite und Data Explorer.
- Die statische Bewerbungsseite liegt unter `infra/homepage/`.
- `data-explorer.service` startet den Docker-Compose-Stack als Systemdienst.
- `postgres_backup.sh` erstellt Datenbankbackups.

Wichtige Dateien:

- `infra/caddy/Caddyfile`: Domains, direkter IP-Fallback, Token-Schutz fuer `/api/*` und `/health`.
- `infra/homepage/index.html`: Bewerbungsseite im Zeitungsstil.
- `infra/homepage/impressum.html`: Impressum und Datenschutz.
- `infra/homepage/styles.css`: Styling der Bewerbungsseite.
- `infra/homepage/assets/mahtab-abdian.webp`: Bewerbungsfoto.
- `infra/homepage/assets/favicon.svg`: Favicon.

## Daten, Logs und Backups

```text
data/
├── raw/
└── processed/

logs/
└── etl/

backups/
├── postgres/
├── 20260513-paper/
├── 20260513-paper-placeholders/
├── 20260513Tcontent/
├── 20260513Tfavicon/
├── 20260513Tnewspaper/
└── 20260513Tphoto/
```

Aufgabe:

- `data/raw/`: Rohdaten, zum Beispiel heruntergeladene Dateien.
- `data/processed/`: bereinigte oder transformierte Zwischenstaende.
- `logs/etl/`: Logs der Datenpipeline.
- `backups/`: manuelle Sicherungen alter Versionen und Datenbankbackups.

Hinweis:

- Backups sind hilfreich zum Zurueckrollen, aber nicht der Ort fuer aktive Entwicklung.
- Grosse Rohdaten sollten nicht unbedacht versioniert werden.

## Dokumentation

```text
docs/
├── api.md
├── architecture.md
├── data_model.md
├── interview_guide.md
├── operations.md
├── performance.md
├── reverse-proxy.md
├── security-check-2026-05-13.md
└── verzeichnisstruktur.md
```

Aufgabe:

- Technische Erklaerungen fuer Architektur, API, Datenmodell, Betrieb und Security.
- `interview_guide.md` hilft, das Projekt in Bewerbungen und Gespraechen zu erklaeren.
- Dieses Dokument (`verzeichnisstruktur.md`) hilft beim Navigieren im Repository.

## Docker-Services

Der Stack besteht aus:

```text
postgres        PostgreSQL 16, nur intern
backend         FastAPI, nur intern
frontend        React-App via Nginx, nur intern
reverse-proxy   Caddy, oeffentlich auf 80/443
```

Oeffentlich erreichbar ist nur der Reverse Proxy. Backend, Frontend und PostgreSQL bleiben in Docker-Netzwerken.

## Was fasse ich wofuer an?

| Aufgabe | Datei/Ordner |
| --- | --- |
| Bewerbungsseite bearbeiten | `infra/homepage/index.html` |
| Impressum bearbeiten | `infra/homepage/impressum.html` |
| Bewerbungsseite stylen | `infra/homepage/styles.css` |
| Foto/Favicon austauschen | `infra/homepage/assets/` |
| Reverse Proxy/Domains/API-Schutz | `infra/caddy/Caddyfile` |
| Data-Explorer-UI bearbeiten | `frontend/src/` |
| Backend-API bearbeiten | `backend/app/` |
| Datenimport bearbeiten | `data_pipeline/` |
| Tabellen/Views/Indexe bearbeiten | `sql/` |
| Deployment starten | `docker-compose.yml`, `docker-compose.prod.yml` |
| Systemdienst pruefen | `infra/systemd/data-explorer.service` |

## Aktuelle Besonderheiten

- Die Bewerbungsseite ist aktuell auch direkt ueber `http://31.70.67.144/` erreichbar.
- Die Data-Explorer-UI ist sichtbar, aber API-Abfragen sind mit Bearer Token geschuetzt.
- `443` ist fuer Domains vorbereitet; direkter HTTPS-Aufruf per IP ist nicht sinnvoll, weil Zertifikate fuer Domains ausgestellt werden.
- Es gibt temporaere Firewall-Regeln fuer direkten Origin-Zugriff, bis Cloudflare/DNS vollstaendig korrekt ist.

## Empfohlener Arbeitsfluss

1. Aenderung in der passenden Datei machen.
2. Bei Frontend-Aenderungen den Frontend-Container neu bauen.
3. Caddy bei Caddyfile-Aenderungen validieren und Reverse Proxy neu laden oder neu erstellen.
4. Mit `curl` oder Browser pruefen.
5. Wichtige Betriebs- oder Security-Aenderungen in `docs/` dokumentieren.
