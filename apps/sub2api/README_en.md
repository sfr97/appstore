# Sub2API

Sub2API is an open-source gateway that turns AI subscriptions (Claude, OpenAI, Gemini, Grok) into a single
standard API, with shared quotas and cost splitting. Downstream clients can call it with the OpenAI-compatible protocol.

- Upstream: <https://github.com/Wei-Shaw/sub2api>
- Image: `weishaw/sub2api`

## Prerequisites

Sub2API does not bundle a database. Before installing:

1. **PostgreSQL** (15+) — install it from the 1Panel app store and create a `sub2api` database.
2. **Redis** (7+) — likewise installed from the 1Panel app store.

Fill both connection strings in the install form:

- `DATABASE_URL`: `postgres://user:pass@host:5432/sub2api?sslmode=disable`
- `REDIS_URL`: `redis://host:6379`

The container joins `1panel-network`, so container names can be used as host names.

## Port and environment

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `PANEL_APP_PORT_HTTP` | Published port; the container always listens on 8080 | yes | 8080 |
| `DATABASE_URL` | PostgreSQL DSN | yes | - |
| `REDIS_URL` | Redis URL | yes | - |
| `TZ` | Time zone | yes | Asia/Shanghai |

Database migrations run at startup; transient PostgreSQL startup errors are retried with bounded backoff.

## Versions and image source

The latest 3 upstream versions are kept (`0.2.30` ~ `0.2.32`).

The compose body follows the upstream Docker Hub instructions; only the image is swapped to the mirrored
`ghcr.io/sfr97/dh-sub2api`, pulled through the Nanjing University proxy `ghcr.nju.edu.cn` (fall back to the
commented `ghcr.io` line if needed). The upstream image supports both `linux/amd64` and `linux/arm64`.
