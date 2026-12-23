## Introduction

**Dozzle** is a lightweight, web-based real-time Docker log viewer. It streams container logs straight to the browser with nothing stored or indexed, using minimal resources. Great for quickly debugging why a container won't start, or tailing several services at once.

## Features

- **Live logs**: streams container stdout/stderr live in the browser; stores no log files
- **Rich search**: fuzzy container-name search, plus regex and SQL queries over logs
- **Split screen**: view several containers side by side
- **Live stats**: real-time CPU and memory per container
- **Multi-host**: connect remote agents to monitor other Docker hosts
- **Tiny**: about 7MB image with minimal memory use

## Usage

Once installed, open:

```
http://<server-ip>:<web-port>/
```

Pick a container on the left to see its live logs.

### Ports

| Port | Purpose |
|---|---|
| 8080 (container) | Web UI, mapped by this package (host port configurable; your 55080 works) |

## ⚠️ Security (very important)

**Dozzle mounts `/var/run/docker.sock`.** The Docker socket is effectively **root-equivalent** on the host — anyone who can reach it can read **every container's** logs and see sensitive data such as environment variables.

So:

- **Never expose this port to the public internet.** Default deploy has no login.
- Keep it on the **LAN / localhost / VPN**, or behind an **authenticated reverse proxy**.
- If you must expose it, enable the built-in login (below) and use HTTPS.

### Optional features (all off by default)

Container actions, container shell, and login are env-gated and off by default. Enabling them widens the attack surface — be careful:

```yaml
environment:
  DOZZLE_ENABLE_ACTIONS: "true"    # start/stop/restart containers
  DOZZLE_ENABLE_SHELL: "true"      # open a shell inside containers
  DOZZLE_AUTH_PROVIDER: "simple"   # built-in login (users db in /data)
```

Add these to the compose `environment` if needed. **After enabling SHELL/ACTIONS, restrict access even more strictly.**

### About /data

`/data` holds Dozzle's own user database (for the simple auth provider). Mounted at `./data` so accounts persist; harmless when auth is off.

## Analytics off

This package sets `DOZZLE_NO_ANALYTICS=true` — otherwise Dozzle sends anonymous usage analytics to Google Analytics.

## Version

Mirrored as `ghcr.io/sfr97/dh-dozzle` (use `ghcr.nju.edu.cn/sfr97/dh-dozzle` in mainland China; same digest as upstream `amir20/dozzle`). Multi-arch: amd64 / arm64 / arm/v6 / arm/v7.

> Note: Dozzle's README example shows an older version number; the actual latest is v11.5.0, which this package uses.

## License

MIT License.
