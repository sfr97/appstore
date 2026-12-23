## Introduction

**Freebie Radar** is a self-hosted aggregator for freebies, deals and related news. It collects from 100+ sources on a schedule, runs an AI second pass to filter out fake offers, separates entries by how they are obtained (giveaway, trial, promotion), and can push to Telegram.

- Upstream: https://github.com/ZiChuanLan/freebie-radar
- Image: `ghcr.io/sfr97/dh-freebie-radar` (use `ghcr.nju.edu.cn/sfr97/dh-freebie-radar` in mainland China; upstream `zichuanlan/freebie-radar`, tags: `latest` / `v1.15.0` / git short SHA)
- License: MIT
- Default port: 8788

## Features

- **Multi-source collection**: 116 built-in sources, scheduled by `COLLECT_CRON` (every 2 hours by default)
- **AI second pass**: calls a Chat Completions / Responses compatible endpoint to filter fake offers
- **Tiered separation**: giveaways, trials and promotions are separated so promotion spam does not pollute real offers
- **Telegram push**: instant, batched or daily digest
- **Web admin**: source operations, entry management, hot-configurable AI engine and push settings
- **Logged-in site ingest**: works with `scripts/pw-collect.mjs` for Zhihu / Xiaohongshu / Xiaoheihe
- **Optional public mode**: with LINUX DO or GitHub OAuth it becomes a multi-user site with per-user state

## Usage

After installation, open:

```
http://<server-ip>:<web-port>/
```

Default port is **8788**.

### Important: admin token (ADMIN_TOKEN)

The management area (push / AI / source operations / entry tagging) is gated by this token.

- **Empty**: the admin area only opens for non-production self-hosting; on a public site or with `production` it is **locked**
- **Recommended**: set a ~24-character random string in the form at install time, or edit `.env` and restart later

Generate one:

```bash
head -c 24 /dev/urandom | base64 | tr -d '/+=' | head -c 24
```

### Important: port binding differs from upstream

Upstream compose publishes **`127.0.0.1:8788`** — loopback only, never public. That is a deliberate safety default meant to pair with a reverse proxy.

This package uses **`0.0.0.0:8788`** instead, otherwise 1Panel's "open" button and LAN access cannot reach the UI.

| Option | When to use |
|---|---|
| **`0.0.0.0` (this package)** | Direct IP + port access, the usual 1Panel setup |
| Change back to `127.0.0.1` | You have a reverse proxy, or want local-only access |

To bind loopback only, edit the `ports` entry in `docker-compose.yml`, replace `0.0.0.0` with `127.0.0.1`, and recreate the container.

**Security note**: binding `0.0.0.0` without `ADMIN_TOKEN` exposes the admin area to the LAN. Set an admin token in production, or put access control in front of a reverse proxy.

### Optional: collecting Cloudflare-protected sites

Collecting sites behind Cloudflare (such as LINUX DO) needs a separate FlareSolverr container. It is **not bundled** here, because upstream implements it with a compose profile that 1Panel apps cannot express cleanly.

Add the service yourself if needed:

```yaml
  flaresolverr:
    image: ghcr.nju.edu.cn/flaresolverr/flaresolverr:latest
    # image: ghcr.io/flaresolverr/flaresolverr:latest
    container_name: ${CONTAINER_NAME}-flaresolverr
    restart: unless-stopped
    mem_limit: 400m
    environment:
      TZ: Asia/Shanghai
      LOG_LEVEL: info
    networks:
      - 1panel-network
```

Then add `FLARESOLVERR_URL: http://${CONTAINER_NAME}-flaresolverr:8191` to the `radar` service `environment`.

## Data and backup

| Host path | Container path | Contents |
|---|---|---|
| `data/` | `/data` | SQLite database `radar.db` and runtime state |

Back up the `data/` directory for a full restore. Upstream states that upgrades migrate the database automatically without data loss.

## Notes

- **Footprint**: based on `node:24-alpine`, roughly 80–100 MiB resident; this package caps it at 256m
- **Hardening**: keeps upstream's `no-new-privileges` and `cap_drop: ALL`
- **First boot is slow**: it initialises 116 sources and creates tables; wait for the health check before opening the UI
- **Pin a version in production**: use a tag such as `v1.1.14` rather than `latest` so you can roll back
- Collection may be blocked from mainland networks; set `HTTP_PROXY` / `HTTPS_PROXY` in `.env`
- Those env vars (proxy, Telegram, AI, OAuth) are **not form fields** here — put them in the compose `environment` or mount a `.env` file