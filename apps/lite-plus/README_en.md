## Introduction

**Lite-Plus** is a self-hosted monitoring and node management panel that branched off [Lite](https://github.com/nuomiiiii/Lite). The server ships a web console, while [Lite-Plus-agent](https://github.com/nuomiiiii/Lite-Plus-agent) collects node status, latency and return-route probes; once authorized, an admin can open remote terminals, manage files and run tasks. On top of that, Lite-Plus manages inbound / outbound / routing / users / subscriptions on each node, plus the host inbound firewall.

- Upstream: <https://github.com/nuomiiiii/Lite-Plus>
- Documentation: <https://nuomiiiii.github.io/Lite-document/>
- Image: `ghcr.io/nuomiiiii/lite-plus` (linux/amd64 and linux/arm64)

## Features

- **Node monitoring**: CPU, memory, disk, network, load, connections, uptime, online state and live traffic.
- **Node management**: inbound, outbound, routing, forwarding, users, plans, certificates and subscriptions pushed down to the agent. Inbounds cover VLESS / VMess / Trojan / Shadowsocks / HTTP / Hysteria2 / TUIC / AnyTLS with TLS / Reality.
- **Host firewall**: per-server inbound rules, ping blocking and default deny; nft / iptables / ufw / firewalld on Linux and the system firewall on Windows.
- **Service protection**: path scanning, request rate and SSH password-guessing bans, with observe-only mode and allowlists.
- **Dashboard and cost center**: preset layouts and module ordering, live and historical refresh, traffic ranking, daily breakdown, renewal calendar and multi-currency cost summary.
- **Latency and return route**: IPv4/IPv6 probes, history curves, loss and jitter, and China Telecom / Mobile / Unicom return-route detection.
- **Notifications**: offline, load, latency/loss and traffic alerts plus daily / weekly / monthly traffic reports across multiple channels.
- **Remote management**: multi-session web terminal, file manager, command clipboard, remote and scheduled tasks. Up to 6 hours per session, ended after 30 minutes idle.
- **MCP proxy**: AI client access, per-node authorization, optional long-term authorization, operation records and revocation.
- **Access and security**: admin login, two-factor authentication, passkeys, session management, built-in HTTPS, reverse proxy and Cloudflare Tunnel.
- **Appearance**: system UI separate from public themes, desktop list and mobile cards, Simplified Chinese / Traditional Chinese / English / Japanese.

## Installation notes

- Default HTTP port **28777** and HTTPS port **37888**. HTTPS stays inactive until enabled in the admin panel; the port is mapped up front so enabling it later does not require recreating the container.
- Data lives in `/app/data` inside the container, holding the SQLite database, metrics store, themes and generated keys. **Back it up before every upgrade.**
- `LITE_DEPLOYMENT=docker` is baked into the image, so in-app self-update stays disabled; upgrade by recreating the container from a newer version in this store.
- The matching agent is [0.2.2.3](https://github.com/nuomiiiii/Lite-Plus-agent/releases/tag/0.2.2.3). Add a node in the panel first, then open "Node config → Deploy command" and run the full command on the target server.
- Remote terminal, file manager and remote execution require both "System settings → General → Allow remote management" in Lite-Plus and `--enable-remote-control` on the agent; both are off by default on new installs.

## Upgrading from Lite

Existing `/opt/lite` installations can choose "upgrade" in the install script and keep their current listen ports. For Docker deployments, keep mounting the existing data directory at `/app/data` to reuse the data.
