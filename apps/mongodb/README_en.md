# MongoDB

Open source document database. Runs the official `mongo` image, mirrored through
`ghcr.nju.edu.cn/sfr97/dh-mongodb` (Nanjing University mirror).

## Versions

| Directory | Upstream | Note |
|-----------|----------|------|
| `8.3.18` | `mongo:8.3.18` | newest line |
| `8.0.4` | `mongo:8.0.4` | 8.0 long-term line |
| `7.0.50` | `mongo:7.0.50` | latest 7.x patch |

Version directories follow Docker upstream tags automatically.

## Install

Three fields: root username (default `mongo`, randomized), root password (randomized) and port (27017).

Connect with the root account; the `admin` database is created on first start:

```bash
mongosh "mongodb://<user>:<password>@<host>:27017/?authSource=admin"
```

Keep `authSource=admin` — the root user lives in `admin`, and pointing at another database fails auth.

## Data directory

Data persists in `./data` of the app directory, mounted at `/data/db`.

## Upgrading

- Patch bumps within a major (8.0.3 → 8.0.4) only need the new image and a restart.
- Major upgrades (7 → 8) require `mongodump` before and `mongorestore` after; MongoDB cannot start on a
  data directory from an older major version.
