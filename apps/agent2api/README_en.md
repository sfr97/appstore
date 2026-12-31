# Agent2API

An AI routing gateway: put your own AI providers behind one OpenAI / Anthropic compatible endpoint. Single container, managed from a web panel.

## Introduction

Agent2API answers the problem of having a pile of AI accounts and endpoints while every client needs its own configuration. It collects those providers into one gateway and exposes a single address downstream: `http://<your-host>:3065/v1`.

From the panel you order accounts by priority, configure load balancing and session stickiness, let it switch accounts on 429s, map upstream models into your own alias groups, and issue scoped gateway keys per client or team member. Request reports cover volume, success rate, token usage, cache hit ratio and a 365-day heatmap, and a request replay view shows which routing rule and account actually served a call.

Beyond the gateway it also manages local agent client configuration: it detects Claude Code, Codex, OpenCode, VS Code Copilot and similar clients, binds a gateway key, previews the diff and applies it in one click, with undo.

- One endpoint for OpenAI Chat / Responses / Images and Anthropic Messages protocols
- AI routing: model mapping, account priority, load balancing, session stickiness, failover
- Gateway security: scoped keys (providers / models / concurrency / quota), captcha on panel login, and fail-closed by default when no key exists
- Outbound proxies: accounts and update tasks can egress through a proxy pool
- Mobile: open `/m` in a browser for the mobile layout, installable as a PWA

## Deployment notes

One container, image `aimodcc/agent2api` (amd64 / arm64), listening on `3065` inside the container; the panel and the gateway share that port. Installation asks only for a host port and a timezone.

Everything persistent lives in `/data` (database, encrypted provider credentials, logs, update backups), mounted to the app's `data/` subdirectory, so recreating the container keeps your configuration.

After install, open `http://<server-ip>:<port>/` and **register the administrator account first** — there is no default password, and the first visitor is prompted to create the admin. If the host is reachable from the internet, register immediately, or set `AGENT2API_PANEL_ENTRY` (6-64 letters/digits, e.g. `my-panel-8a3f`) in the app's Parameters page and recreate the container so the panel is only reachable under that secret path.

When putting a reverse proxy in front, note that the gateway lives under `/v1/*` while the panel takes the remaining paths on the same port; set `AGENT2API_TRUSTED_PROXIES` to the proxy IP/CIDR so the panel sees real client addresses.

## Common environment variables

All optional, add them on the app's Parameters page:

| Variable | Purpose | Default |
|---|---|---|
| `AGENT2API_PANEL_ENTRY` | Secret path for the panel; other paths return 404 | unset, panel exposed directly |
| `AGENT2API_ADMIN_USER` / `AGENT2API_ADMIN_PASSWORD` | Pre-seed an admin (password is bcrypt-hashed at startup) | unset, register on first visit |
| `AGENT2API_PROXY_API_KEY` | Pre-seed one gateway key | unset, create it in the panel |
| `AGENT2API_PROXY_PORT` | Gateway listen port | `3065` |
| `AGENT2API_TLS_CERT` / `AGENT2API_TLS_KEY` | Set both to serve panel and gateway over HTTPS | unset, HTTP only |
| `AGENT2API_TRUSTED_PROXIES` | Trusted proxy IP/CIDR list, comma separated | empty, forwarded headers ignored |
| `AGENT2API_ALLOW_NO_KEY` | Set `1` to disable fail-closed, **intranet only** | off |
| `AGENT2API_IP_WHITELIST` | Global IP allowlist (IP/CIDR, comma separated) | unset |

See `docs/install.md` upstream for the full list.

## Links

- Upstream repository: <https://github.com/aimod-cc/Agent2API>
- Website and docs: <https://agent2api.dev/docs>
- Image: <https://hub.docker.com/r/aimodcc/agent2api>
