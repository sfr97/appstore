# frps — frp server

## Introduction

frps is the server side of [frp](https://github.com/fatedier/frp) (fast reverse proxy). It runs on a host with a public IP, accepts connections from frpc clients and forwards internal services by port, subdomain or custom domain — so a NAS, router, home lab or dev machine without a public IP becomes reachable from the internet.

A built-in dashboard shows connected clients, per-tunnel traffic and live connection state. TCP, UDP, HTTP and HTTPS forwarding are supported, together with forced TLS, virtual-host routing, wildcard subdomains, port allow-lists and a per-client port cap.

This app is built on the `snowdreamtech/frps` image (frp 0.73.0, Alpine based, small footprint). The upstream image is slow to pull from mainland China, so this repository mirrors it to `ghcr.io/sfr97/dh-frps` and serves it through the Nanjing University mirror `ghcr.nju.edu.cn`.

## Usage

1. During install fill in: **service port** (frpc connects here, default 7000), **dashboard port** (default 7500), **dashboard username/password** and the **auth token**.
2. Open `http://<server-public-ip>:7500` and sign in with those credentials.
3. Open both TCP ports in your cloud security group and host firewall, and the **UDP** service port as well if you want QUIC.
4. Install the **frpc** app on the internal machine, using this host's public IP, the same port and the same auth token.
5. Append your `[[proxies]]` tunnel definitions to frpc's `data/frpc.toml` and restart the container.

## Configuration

The config file is `data/frps.toml` in the install directory, mounted at `/etc/frp/frps.toml`.

Ports, dashboard credentials and the auth token are read from the app form through environment-variable placeholders (`bindPort = {{ .Envs.FRPS_BIND_PORT }}`), so changing a port in the 1Panel app parameters and restarting keeps `bindPort` and the published port in sync. You can also hard-code any value by replacing the placeholder line with a literal, e.g. `bindPort = 7000`. Advanced options such as `vhostHTTPPort`, `subDomainHost` and `allowPorts` are listed as comments at the end of the file — uncomment them and restart.

TLS certificates live in `data/ssl/` (mounted at `/etc/frp/ssl`).

## Notes

- The **auth token must match frpc**. The default `change-me-frp-token` is only a placeholder — change it before real use.
- Once exposed to the internet the dashboard port will be scanned: use a strong password and restrict that port to trusted IPs where possible.
- To serve HTTP tunnels on 80/443 you must additionally publish `vhostHTTPPort`/`vhostHTTPSPort`; this package does not publish them by default.
- The service port is published on both TCP (frpc control connection) and UDP (QUIC, `quicBindPort` defaults to `bindPort`). Remove the UDP line if you do not need it.

## Image

```
ghcr.nju.edu.cn/sfr97/dh-frps:0.73.0-alpine   # default, accelerated in mainland China
ghcr.io/sfr97/dh-frps:0.73.0-alpine           # use if the Nanjing mirror is unreachable
snowdreamtech/frps:0.73.0-alpine              # upstream original
```
