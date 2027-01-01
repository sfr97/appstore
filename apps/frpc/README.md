# frpc 内网穿透客户端

## 产品介绍

frpc 是 [frp](https://github.com/fatedier/frp)（fast reverse proxy）的客户端。它运行在没有公网 IP 的内网机器上，主动向 frps 服务端发起连接，建立隧道后把本机或局域网内的服务映射到服务端，外网就能通过服务端的 IP 和端口访问到这些服务。

典型用途：把家里的 NAS 管理页、路由器后台、Jellyfin、群晖、开发机 SSH、数据库、摄像头等暴露到公网，而不需要申请公网 IP 或做端口映射。支持 TCP、UDP、HTTP、HTTPS 以及 P2P 穿透（xtcp），一个客户端可以同时挂多条隧道。

本应用基于 `snowdreamtech/frpc` 镜像（frp 0.73.0，Alpine 基础）。原镜像在国内拉取很慢，仓库已把它转存到 `ghcr.io/sfr97/dh-frpc` 并通过南大镜像 `ghcr.nju.edu.cn` 加速。

## 使用说明

1. 先装好 **frps** 服务端应用，拿到它的公网 IP、服务端口和认证密钥。
2. 在本内网机器上安装 frpc，表单里填 **服务端地址**、**服务端端口**（默认 7000）、**认证密钥**（必须和服务端一致）。
3. 进入安装目录编辑 `data/frpc.toml`，在末尾追加 `[[proxies]]` 隧道规则，例如：

   ```toml
   [[proxies]]
   name = "nas"
   type = "tcp"
   localIP = "host.docker.internal"
   localPort = 5000
   remotePort = 15000
   ```

4. 重启 frpc 容器，然后在服务端的 Dashboard 里应该能看到这条隧道，外网用 `服务端IP:15000` 即可访问。

## 配置说明

配置文件是安装目录下的 `data/frpc.toml`，容器内挂载到 `/etc/frp/frpc.toml`。

服务端地址、端口和认证密钥用环境变量占位符从应用表单读取，改完表单值重启容器即生效。隧道规则需要你自己写进配置文件。

**localIP 怎么填**：

- 服务跑在 **docker 宿主机**上 → 填 `host.docker.internal`（compose 里已配 `host-gateway`，容器内可解析到宿主机）。
- 服务是 **同一个 1panel-network 里的其它容器** → 填容器名，比如 `jellyfin`。
- 服务在 **局域网另一台机器** → 填那台机器的内网 IP，比如 `192.168.1.10`。
- 填 `127.0.0.1` 只会指向 frpc 容器自己，通常不是你要的。

`data/ssl/` 挂到 `/etc/frp/ssl`，需要给 HTTPS 隧道配证书时可以放这里。

## 注意事项

- **认证密钥必须和 frps 一致**，不一致会一直重连失败。
- `remotePort` 是服务端上对外开放的端口，要在 frps 的允许范围内（如果配了 `allowPorts`），并且云厂商安全组要放行。
- 本应用不对外暴露任何端口（frpc 只主动出站），端口都在服务端那边开。
- 默认的 `change-me-frp-token` 只是占位，正式使用前改成和服务端相同的自定义值。

## 镜像

```
ghcr.nju.edu.cn/sfr97/dh-frpc:0.73.0-alpine   # 默认，国内加速
ghcr.io/sfr97/dh-frpc:0.73.0-alpine           # 南大镜像不通时改用这个
snowdreamtech/frpc:0.73.0-alpine              # 上游原始镜像
```
