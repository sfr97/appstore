## Introduction

**Whois** is a Go service that turns classic WHOIS plus modern RDAP into a single HTTP interface: one GET request returns structured JSON for a domain, an IPv4/v6 address (CIDR prefixes too) or an ASN. Unicode domains are converted to Punycode automatically.

It is an API service with **no web UI** - opening it in a browser returns JSON by design.

## Features

- `GET /example.com`, `GET /ip/192.0.2.1`, `GET /autnum/205794` and typed paths
- RDAP first, WHOIS fallback when a ccTLD is not parsed yet
- Memory cache by default (Redis optional), with `X-Cache` and `Cache-Control` headers
- API keys via `WHOIS_AUTH_KEYS`; empty leaves the service open
- `/health`, `/ready`, `/info`, `/metrics`, `/openapi.json`
- `POST /batch` (off by default) and `POST /mcp` for AI assistants

## Usage

```
http://<server-ip>:<port>/example.com
http://<server-ip>:<port>/ip/8.8.8.8
```

```bash
curl http://<server-ip>:<port>/example.com
curl -H "Authorization: Bearer <your-key>" http://<server-ip>:<port>/ip/1.1.1.1
```

See `GET /openapi.json` for the full OpenAPI 3.1 description.

## Configuration

| Variable | Meaning | Default |
|---|---|---|
| `WHOIS_RATE_LIMIT` | Max concurrent requests | 60 |
| `WHOIS_REDIS_ADDR` | Redis address; empty means memory cache only | empty |
| `WHOIS_AUTH_KEYS` | Comma-separated API keys; empty means open | empty |
| `WHOIS_LOG_LEVEL` | debug / info / warn / error | info |
| `WHOIS_BOOTSTRAP_INTERVAL` | RDAP server list refresh (seconds) | 86400 |
| `WHOIS_BATCH_ENABLED` | Bulk query endpoint | false |

## Notes

- The service is unauthenticated by default; set `WHOIS_AUTH_KEYS` before exposing it.
- `WHOIS_RATE_LIMIT` limits concurrency, not per-client frequency - add rate limiting at your reverse proxy.
- Batch queries are off by default to avoid amplifying requests against registries.
