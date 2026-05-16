# Reverse Proxy Routing

Stand: 2026-05-13

## Zielbild

- `abdian.de` und `www.abdian.de` liefern eine statische Bewerbungs-Homepage.
- `/impressum`, `/legal/impressum`, `/rechtliches/impressum` und `/datenschutz` liefern die lokale Impressums- und Datenschutzseite.
- `data-explorer.abdian.de` fuehrt zum Data-Explorer-Stack auf diesem Server.
- Die Data-Explorer-UI ist oeffentlich sichtbar. API-Queries unter `/api/*` und `/health` werden nur mit passendem Bearer-Token verarbeitet.
- Port 80 und 443 sind im Compose-Setup vorbereitet.

## Aktueller Zustand

Die Domain-Bloecke sind absichtlich als HTTP-only konfiguriert:

```caddyfile
http://abdian.de, http://www.abdian.de
http://data-explorer.abdian.de
```

Grund: Zum Zeitpunkt der Einrichtung zeigte `abdian.de` noch nicht auf diesen Server. Caddy wuerde sonst sofort Let's-Encrypt-Zertifikate anfordern, die Validierung wuerde fehlschlagen und es kaeme zu unnoetigen ACME-Retries.

## DNS-Umschaltung

Beim DNS-Provider, z. B. STRATO, sollten die Records auf diesen Server zeigen:

- `abdian.de` A -> `31.70.67.144`
- `www.abdian.de` CNAME -> `abdian.de` oder A -> `31.70.67.144`
- `data-explorer.abdian.de` A -> `31.70.67.144`

Optional kann IPv6 gesetzt werden, wenn die Erreichbarkeit ueber IPv6 gewuenscht und geprueft ist:

- AAAA -> `2a01:239:4dc:a100::1`

## HTTPS aktivieren

Nachdem DNS auf diesen Server zeigt und Port 443 von aussen erreichbar ist:

1. In `infra/caddy/Caddyfile` die `http://`-Praefixe vor den Domainnamen entfernen.
2. Reverse Proxy neu laden oder neu erstellen.

Beispiel:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d reverse-proxy
```

Caddy sollte dann automatisch oeffentliche Zertifikate ausstellen und HTTP auf HTTPS umleiten.

## Data-Explorer-Zugriff

Der Reverse Proxy liefert die React-Oberflaeche ohne Token aus, schuetzt aber API und Healthcheck:

```caddyfile
handle /api/* { ... Bearer token ... }
handle /health { ... Bearer token ... }
handle { reverse_proxy frontend:80 }
```

Das Frontend speichert den eingegebenen API-Token im Browser-Local-Storage und sendet ihn als `Authorization: Bearer ...` an API-Requests. Ohne Token bleibt die Oberflaeche sichtbar, aber Such- und Statistikabfragen werden nicht gestartet.

## Dateien

- Caddy: `infra/caddy/Caddyfile`
- Homepage: `infra/homepage/index.html`
- Impressum: `infra/homepage/impressum.html`
- Styles: `infra/homepage/styles.css`
- Compose-Ports und Volume: `docker-compose.yml`, `docker-compose.prod.yml`
