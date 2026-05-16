# Security-Check Server

Stand: 2026-05-13 15:50 UTC

## Kurzfazit

- HTTPS ist fuer `abdian.de`, `www.abdian.de` und `data-explorer.abdian.de` aktiv.
- HTTP-Anfragen auf die Domain werden per `308` auf HTTPS umgeleitet.
- Update 2026-05-13 17:50 UTC: Webtraffic auf `80/tcp` und `443/tcp` ist temporaer wieder direkt aus dem Internet erlaubt, damit die Origin-IP erreichbar ist, bis DNS/Cloudflare sauber umgestellt ist.
- Docker veroeffentlicht nach aussen nur den Reverse Proxy auf `80/tcp` und `443/tcp`.
- Die Data-Explorer-UI ist sichtbar, API-Routen sind weiterhin per Bearer Token geschuetzt.

## Durchgefuehrte Aenderungen

- Caddy-Domainbloecke von HTTP-only auf automatische HTTPS-Verwaltung umgestellt.
- Docker-Compose-Production-Portfreigabe auf TCP `80` und TCP `443` reduziert; UDP `443` wird nicht mehr hostseitig veroeffentlicht.
- UFW-Regeln fuer alle offiziellen Cloudflare IPv4- und IPv6-Ranges gesetzt.
- Breite UFW-Regel `80/tcp ALLOW Anywhere` entfernt.
- Persistente Docker-Schutzregeln in `/etc/ufw/after.rules` und `/etc/ufw/after6.rules` ergaenzt, damit Docker-NAT die UFW-Policy fuer die veroeffentlichten Webports nicht umgeht.
- Update 2026-05-13 17:50 UTC: Fuer die DNS-Uebergangsphase wurden temporaere UFW-Regeln `80/tcp Anywhere` und `443/tcp Anywhere` gesetzt. Der direkte HTTP-IP-Fallback liefert die Bewerbungs-Homepage aus.
- Backups der alten UFW-Dateien erstellt:
  - `/etc/ufw/after.rules.bak-20260513T154502Z`
  - `/etc/ufw/after6.rules.bak-20260513T154502Z`
- Backup der alten Caddyfile erstellt:
  - `/srv/data-explorer/infra/caddy/Caddyfile.bak-20260513T1550Z`
  - `/srv/data-explorer/infra/caddy/Caddyfile.bak-20260513Tdirectip`

Cloudflare-Quellen:

- https://www.cloudflare.com/ips/
- https://www.cloudflare.com/ips-v4
- https://www.cloudflare.com/ips-v6

## Verifikation

- `https://abdian.de/`: `HTTP/2 200`
- `https://www.abdian.de/`: `HTTP/2 200`
- `https://data-explorer.abdian.de/search`: `HTTP/2 200`
- `http://data-explorer.abdian.de/search`: `308 Permanent Redirect` auf HTTPS
- `https://data-explorer.abdian.de/api/search` ohne Token: `401 Unauthorized`
- `https://data-explorer.abdian.de/health` mit Token: `200`
- Update 2026-05-13 17:50 UTC: `http://31.70.67.144/` liefert die Bewerbungs-Homepage mit `200 OK`.
- Caddy-Konfiguration: `Valid configuration`
- Caddy-Logs: Zertifikate erfolgreich von Let's Encrypt fuer alle drei Domains bezogen.

## Docker-Portfreigaben

Hostseitig veroeffentlicht:

- `data-explorer-reverse-proxy-1`: `0.0.0.0:80->80/tcp`, `[::]:80->80/tcp`
- `data-explorer-reverse-proxy-1`: `0.0.0.0:443->443/tcp`, `[::]:443->443/tcp`

Nicht hostseitig veroeffentlicht:

- Reverse Proxy: `2019/tcp` nur intern, `443/udp` ohne Host-Binding
- Frontend: `80/tcp` nur intern
- Backend: `8000/tcp` nur intern
- Postgres: `5432/tcp` nur intern

Host-Listener nach dem Umbau:

- Public TCP: `22`, `80`, `443`
- Keine public UDP-`443`-Freigabe mehr sichtbar
- DNS-Stub und VS-Code-Ports nur lokal auf `127.0.0.x`

## Firewall-Status

UFW:

- Status: aktiv
- Default: deny incoming, allow outgoing, deny routed
- SSH `22/tcp`: weiterhin offen fuer IPv4 und IPv6
- Web `80/tcp` und `443/tcp`: temporaer offen fuer Anywhere, zusaetzlich bleiben die Cloudflare-Regeln vorhanden

Docker-Sonderfall:

- Docker hat eigene NAT- und Forwarding-Regeln fuer publizierte Ports.
- Deshalb wurden zusaetzlich `DOCKER-USER`-Regeln eingebaut.
- Update 2026-05-13 17:50 UTC: Die `DOCKER-USER`-Regeln enthalten temporaer eine direkte Allow-Regel fuer eingehende Webports, damit Origin-IP-Zugriff funktioniert.

## Security-Befunde

- SSH ist solide konfiguriert: `PermitRootLogin no`, `PasswordAuthentication no`, `KbdInteractiveAuthentication no`, `PubkeyAuthentication yes`.
- SSH ist aber weiterhin weltweit erreichbar; im Journal sind laufende Login-Scans gegen ungueltige User sichtbar.
- `fail2ban` ist nicht installiert.
- `unattended-upgrades` ist aktiv und enabled.
- Es sind einige Paketupdates verfuegbar, unter anderem `iproute2`, `open-vm-tools` und `libheif`.
- Die Datei `/srv/data-explorer/.env` ist mit `600 deploy:deploy` gut gegen Mitlesen geschuetzt.
- `deploy` und `seconduser` sind in der Docker-Gruppe; das ist praktisch, aber sicherheitstechnisch root-aehnlicher Zugriff.
- Container laufen nicht privileged. Backend laeuft als `appuser`; Reverse Proxy, Frontend und Postgres laufen mit Default-User/root im Container.
- Keine fehlgeschlagenen systemd Units gefunden.

## Wichtige DNS-Warnung

Aktuelle lokale DNS-Aufloesung zeigt noch direkte bzw. alte Origin-Ziele:

- `abdian.de` und `www.abdian.de`: IPv4 `185.181.104.242`, IPv6 `2a01:239:4dc:a100::1`
- `data-explorer.abdian.de`: IPv4 `31.70.67.144`, IPv6 `2a01:239:4dc:a100::1`

Wenn der Webtraffic nur noch von Cloudflare-IP-Ranges erlaubt ist, muessen die DNS-Records in Cloudflare proxied sein. Oeffentliche DNS-Antworten sollten dann Cloudflare-IPs liefern, nicht direkt die Origin-IP. Sonst koennen echte Besucher den Server nicht erreichen.

## Empfohlene naechste Schritte

- Cloudflare DNS fuer `abdian.de`, `www.abdian.de` und `data-explorer.abdian.de` pruefen und Proxy aktivieren.
- Alte oder direkte `AAAA`-Records entfernen oder korrekt ueber Cloudflare proxyen.
- SSH auf feste Admin-IP, VPN oder Cloudflare Tunnel/Zero Trust einschraenken.
- Optional `fail2ban` installieren oder UFW SSH rate limiting aktivieren.
- Paketupdates einspielen und danach kurz testen.
- Cloudflare-IP-Refresh automatisieren, falls Cloudflare seine Ranges aendert.
- Optional Container-Haertung: Reverse Proxy und Frontend non-root, wo sinnvoll read-only RootFS.
