# frpc — frp client

## Introduction

frpc is the client side of [frp](https://github.com/fatedier/frp) (fast reverse proxy). It runs on a machine without a public IP, dials out to an frps server and, once a tunnel is established, publishes local or LAN services through that server so they become reachable from the internet.

Typical use: exposing a home NAS admin page, router console, Jellyfin, Synology, a dev box over SSH, a database or an IP camera without a public IP or router port forwarding. TCP, UDP, HTTP and HTTPS plus P2P (xtcp) tunnels are supported, and one client can run many tunnels at once.

This app is built on the `snowdreamtech/frpc` image (frp 0.73.0, Alpine based). The upstream image is slow to pull from mainland China, so this repository mirrors it to `ghcr.io/sfr97/dh-frpc` and serves it through the Nanjing University mirror `ghcr.nju.edu.cn`.

## Usage

1. Install the **frps** server app first and note its public IP, service port and auth token.
2. Install frpc on the internal machine, filling in **server address**, **server port** (default 7000) and the **auth token** (must match the server).
3. Edit `data/frpc.toml` in the install directory and append a `[[proxies]]` block:

   ```toml
   [[proxies]]
   name = "nas"
   type = "tcp"
   localIP = "host.docker.internal"
   localPort = 5000
   remotePort = 15000
   ```

4. Restart the frpc container. The tunnel should appear in the frps dashboard, and `server-ip:15000` becomes reachable from outside.

## Configuration

The config file is `data/frpc.toml` in the install directory, mounted at `/etc/frp/frpc.toml`. Server address, port and token come from the app form via environment-variable placeholders — change them in the form and restart. Tunnel definitions are yours to write.

**How to set localIP:**

- Service on the **docker host** → `host.docker.internal` (the compose file sets `host-gateway`, so the container resolves it to the host).
- Service in **another container on 1panel-network** → the container name, e.g. `jellyfin`.
- Service on **another LAN machine** → that machine's LAN IP, e.g. `192.168.1.10`.
- `127.0.0.1` only points at the frpc container itself, which is usually not what you want.

`data/ssl/` is mounted at `/etc/frp/ssl` for certificates used by HTTPS tunnels.

## Notes

- The **auth token must match frps**; a mismatch causes endless reconnect attempts.
- `remotePort` is the port opened on the server. It must fall inside the server's `allowPorts` range (if configured) and be allowed by the cloud security group.
- This app publishes no ports — frpc only dials out; ports are opened on the server side.
- The default `change-me-frp-token` is a placeholder. Replace it with the same custom value used on the server.

## Image

```
ghcr.nju.edu.cn/sfr97/dh-frpc:0.73.0-alpine   # default, accelerated in mainland China
ghcr.io/sfr97/dh-frpc:0.73.0-alpine           # use if the Nanjing mirror is unreachable
snowdreamtech/frpc:0.73.0-alpine              # upstream original
```
