# PostgreSQL

Open source relational database. Runs the official `postgres` image (`-alpine` variant), mirrored through
`ghcr.nju.edu.cn/sfr97/dh-postgres` (Nanjing University mirror) for fast pulls in mainland China.

## Versions

| Directory | Upstream | Note |
|-----------|----------|------|
| `19.0-alpine` | `postgres:19.0-alpine` | newest major |
| `18.7-alpine` | `postgres:18.7-alpine` | latest 18.x patch |
| `18.6-alpine` | `postgres:18.6-alpine` | previous 18.x patch |

Version directories follow Docker upstream tags automatically and stay inside the `-alpine` suffix family,
so `-bookworm` / `-trixie` variants never replace them.

## Install

1. Search for "PostgreSQL" in the app store and pick a version.
2. The form has three fields: username (default `user`, randomized), password (randomized) and port (5432).

The `postgres` database is created for you; connect with the credentials from the form:

```bash
psql -h <host> -p 5432 -U <user> -d postgres
```

## Data directory

Data lives in `./data` of the app directory, mounted at `/var/lib/postgresql` in the container.

Since PostgreSQL 18 the official image moved `PGDATA` from `/var/lib/postgresql/data` to
`/var/lib/postgresql/<major>/docker`, so the mount point is the parent directory. Do **not** change it to
`/var/lib/postgresql/data`: on 18+ that would write into the container layer and lose data on recreation.

## Upgrading

- Patch bumps within a major (18.6 → 18.7) only need the new image and a restart.
- Major upgrades (18 → 19) require `pg_upgrade` or a logical dump/restore. Back up `./data` first.
