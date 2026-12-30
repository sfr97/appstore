## Introduction

**NginxPulse** is an Nginx access-log analytics panel: point it at your log directory and get page views, unique visitors, referrers, visitor geography, crawler share, slow requests and status-code breakdowns, with hourly and daily reports. PostgreSQL ships inside the image, so one container is enough.

## Features

- PV / UV with hourly and daily trends
- Referrers, user agents and IP geolocation (queries `ip-api.com` by default, needs egress)
- Crawler separation
- Slow requests and 4xx/5xx analysis
- Mobile views at `http://IP:port/m` (overview, daily, realtime, logs)
- Single image bundling frontend, backend and PostgreSQL

## Usage

**Mount the log directory first.** The default `./logs` maps to `/share/logs` in the container; point it at wherever your Nginx writes logs. With 1Panel's OpenResty the site logs usually live under:

```
/opt/1panel/apps/openresty/openresty/www/logs/
```

Use the real path from your panel. The container can only read what you mount - a wrong path simply produces no data.

Open `http://<server-ip>:<web-port>`. The first visit shows a setup wizard: site, log path inside the container (for example `/share/logs`), and database (leave empty to use the built-in PostgreSQL). **Finish setup on a desktop**; the mobile `/m` view asks you to.

Keep both ports: 8088 serves the UI, 8089 the backend API the page calls directly.

## Notes

- The container runs as `PUID`/`PGID` (default 1000). Permission mismatches are the usual cause of empty reports: `chown -R 1000:1000 nginxpulse_data pgdata` and make the log folder readable.
- Do not delete `pgdata` - that is the embedded database.
- Keep `stop_grace_period: 90s` so PostgreSQL shuts down consistently.
- Timezone must be right, otherwise every statistic shifts.
- Needs outbound access to `ip-api.com` unless you self-host geolocation.
- Since 1.5.3 SQLite is gone; external databases must be PostgreSQL.
