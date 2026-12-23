## Introduction

**MyIP** is an open-source all-in-one IP toolbox that gathers the scattered utilities you reach for when debugging network problems into a single web page: IP geolocation and ASN lookup, WebRTC and DNS leak tests, speed and global latency tests, MTR, Whois, subnet math, and more. Self-host it with one command instead of relying on a third-party site.

- Upstream: https://github.com/jason5ng32/MyIP
- Docs: https://docs.ipcheck.ing
- Image: `ghcr.io/sfr97/dh-myip` (use `ghcr.nju.edu.cn/sfr97/dh-myip` in mainland China; upstream `jason5ng32/myip`, tags carry a `v` prefix, e.g. `v8.2.0`)
- Online demo: https://ipcheck.ing
- Default port: 18966

## Features

**IP and identity**
- **IP cards**: IPv4/IPv6 detected side by side from several independent sources, with country, region, city, ASN, organisation and local timezone
- **IP lookup**: the same detail for any IP you enter
- **Snapshots**: every homepage visit saves a snapshot of all results; compare any two like a code diff. Data stays in your browser
- **Browser fingerprint**: multiple fingerprinting methods, plus what makes you identifiable

**Leaks and privacy**
- **WebRTC detection**: exposes IPs leaked through WebRTC and whether privacy hardening is on
- **DNS leak test**: shows which DNS egress actually resolves your queries, to judge VPN/proxy leak risk
- **Ad and tracker blocking check**: what your blocker, browser, DNS filter, VPN or router actually blocks
- **Security checklist**: 258 items across 12 domains, progress stored in your browser

**Network tests**
- **Connectivity**: up to 60 self-chosen sites, multi-round minimum latency, with curated import lists
- **Speed test**: download, upload and latency measured over the edge network
- **Global latency**: ping a target from Globalping probes worldwide
- **MTR**: traceroute from global probes to see the real path
- **Censorship test**: where a site is blocked and by what means
- **Split-tunnel test**: verify your proxy rules behave as intended

**Lookup and infrastructure**
- **DNS resolution**: resolve a domain through many resolvers grouped by country, exposing hijacking or poisoning
- **Whois / MAC lookup / IP calculator**: domain, IP and AS queries; NIC vendor identification; subnet and base conversion
- **Bulk IP lookup**: paste an IP list or raw Nginx/Apache/firewall/CDN logs
- **ASN profiles**: registration data, global rank, traffic mix, announced prefixes with RPKI status, upstream topology

**Platform**
- Shareable diagnostic reports (expiring read-only links), a curl API, dark mode, PWA, hotkeys, multiple languages

## Important: two required settings

These are not optional — the app is unusable without them.

### 1. MaxMind credentials (required)

Geolocation and ASN lookups rely on the MaxMind GeoLite2 offline database. **Without credentials the MaxMind source answers 503** and IP cards show no location.

Credentials are free:

1. Sign up at https://www.maxmind.com/en/geolite2/signup
2. Open "Manage License Keys" and generate a key
3. Fill in `MaxMind Account ID` and `MaxMind License Key` in the 1Panel app parameters

The first boot downloads the GeoLite2 datasets (several hundred MB) over a few minutes; 503s from related endpoints during that window are expected.

### 2. ALLOWED_DOMAINS (required with a real domain)

This is the backend host allowlist. **When serving a domain without it configured, every request gets 403.**

- Accessing by IP and port: may be left empty
- Accessing through a domain or reverse proxy: required, comma-separated, **no scheme**

```
ip.example.com,dns.example.com
```

## Usage

After installation, open:

```
http://<server-ip>:<web-port>/
```

Default port is **18966**.

### Ports

Two Node processes run in the container: `frontend-server.js` on **18966** and `backend-server.js` on **11966**. The image only `EXPOSE`s 18966, and the frontend proxies `/api` to the backend.

**So only 18966 needs mapping.** 11966 must not be published.

| Port | Purpose | This package |
| --- | --- | --- |
| 18966 (container) | Web UI and API entry | Published, default 18966 |
| 11966 (container) | Backend API | **Not published**, internal only |

## Data and backup

Offline datasets live next to the code (`/app/common/<name>-db`), not under `/app/data`. This package bind-mounts all five so they survive a rebuild:

| Host path | Container path | Contents |
| --- | --- | --- |
| `datasets/maxmind-db/` | `/app/common/maxmind-db` | MaxMind GeoLite2 |
| `datasets/as-org-db/` | `/app/common/as-org-db` | AS organisation database |
| `datasets/as-rel-db/` | `/app/common/as-rel-db` | AS relationship database |
| `datasets/oui-db/` | `/app/common/oui-db` | MAC vendor database |
| `datasets/peeringdb-db/` | `/app/common/peeringdb-db` | PeeringDB |

The datasets total several hundred MB, so mounting them avoids re-downloading on every rebuild. The app keeps no other persistent state — snapshots and checklist progress live in your browser.

## Notes

- **Image tags carry a `v` prefix.** `8.2.0` does not exist; use `v8.2.0`.
- **Datasets auto-update daily**, controlled by `DATASET_UPDATE_CRON` (default `30 4 * * *`, container-local time). Set `DATASET_AUTO_UPDATE` to `false` to disable.
- **First boot is slow.** MaxMind, CAIDA and PeeringDB datasets are downloaded; some features are unavailable during that window — that is not a failure.
- The container runs as `root` (the image declares no USER); `stdin_open` and `tty` follow the upstream compose file.
- To enable shareable diagnostic reports behind a reverse proxy you additionally need `CLOUDFLARE_API_KEY` / `CLOUDFLARE_ACCOUNT_ID` / `CLOUDFLARE_KV_NAMESPACE_ID` (KV needs Edit permission). Those are not exposed as form fields; add them to the compose `environment` manually.