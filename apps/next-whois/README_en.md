# Next Whois

A modern WHOIS / RDAP lookup tool built with Next.js. Single container, no database required.

## Introduction

Next Whois turns "who owns this domain / IP / ASN" into one clean page. Type a domain, an IPv4 or IPv6 address, an ASN (`AS15169`) or a CIDR block into the box and press enter. Lookups run RDAP first with a WHOIS fallback, and results are grouped by section (registrar, created/expiry dates, domain status, nameservers, registrant) while the exact upstream body stays available in a collapsible raw view for verification.

The interface is a responsive Shadcn UI + Tailwind build that works on phones, tablets and desktops, with dark/light themes that follow the system and a manual toggle, plus eight languages: English, Simplified and Traditional Chinese, Japanese, Korean, German, French and Russian. It also installs as a PWA. Local history remembers previous queries with search, filtering and keyboard shortcuts.

Beyond the web UI it exposes an open API: `GET /api/lookup?query=example.com` returns the merged JSON, and the built-in `/docs` page has interactive examples.

- Domain / IPv4 / IPv6 / ASN / CIDR lookups, RDAP-first with WHOIS fallback
- EPP status codes with human-readable explanations, registrar and NS branding icons
- Optional Redis server-side caching and Moz DA/PA metrics (off unless configured)
- Dynamic Open Graph images via `/api/og`

## Deployment notes

One container, image `programzmh/next-whois-ui` (amd64 / arm64), listening on `3000` inside the container; installation only asks for a host port and a timezone. Upstream publishes only the `latest` tag, so there is no version to pin; recreating the container pulls whatever is latest at that moment.

History lives in the browser, so the container keeps no persistent volume and can be recreated freely.

## Optional environment variables

All of them may be left empty:

| Variable | Purpose | Default |
|---|---|---|
| `REDIS_HOST` / `REDIS_PORT` / `REDIS_PASSWORD` / `REDIS_DB` | Enable server-side caching | caching stays off |
| `REDIS_CACHE_TTL` | Cache TTL in seconds | `3600` |
| `NEXT_PUBLIC_HISTORY_LIMIT` | Max history entries, `-1` for unlimited | `-1` |
| `NEXT_PUBLIC_MAX_WHOIS_FOLLOW` | Domain WHOIS follow depth | `0` |
| `MOZ_ACCESS_ID` / `MOZ_SECRET_KEY` | Moz DA/PA/Spam metrics | hidden |

> `NEXT_PUBLIC_*` values are inlined by Next.js at build time, so changing them at runtime does not alter the built page; site title and description must be customised when building the image.

## Links

- Upstream: <https://github.com/zmh-program/next-whois>
- Demo: <https://who.zmh.me>
- API docs: <https://who.zmh.me/docs>
