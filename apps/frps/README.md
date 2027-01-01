# frps 内网穿透服务端

## 产品介绍

frps 是 [frp](https://github.com/fatedier/frp)（fast reverse proxy）的服务端。它部署在带公网 IP 的机器上，接收 frpc 客户端发起的连接，把内网服务按端口、子域名或自定义域名转发出去，从而让家里的 NAS、路由器、开发环境、群晖、路由器后台等没有公网 IP 的设备可以从外网访问。

内置 Dashboard 管理界面，可以实时看到在线客户端、每条隧道的流量和连接状态。支持 TCP、UDP、HTTP、HTTPS 全类型转发，支持 TLS 强制加密、虚拟主机路由、子域名泛解析、端口白名单和单客户端端口数限制。

本应用基于 `snowdreamtech/frps` 镜像（frp 0.73.0，Alpine 基础，体积小）。原镜像在国内拉取很慢，仓库已把它转存到 `ghcr.io/sfr97/dh-frps` 并通过南大镜像 `ghcr.nju.edu.cn` 加速。

## 使用说明

1. 安装时按表单填写：**服务端口**（frpc 连这里，默认 7000）、**Dashboard 端口**（默认 7500）、**Dashboard 用户名/密码**、**认证密钥**。
2. 安装完成后浏览器打开 `http://服务器公网IP:7500`，用上面填的账号密码登录 Dashboard。
3. 云厂商安全组和系统防火墙都要放行这两个端口（TCP），另外建议放行服务端口的 **UDP**（QUIC 传输用）。
4. 在另一台内网机器上安装 **frpc** 应用，服务端地址填本机公网 IP，端口和认证密钥填成和这里一致的值。
5. 在 frpc 的 `data/frpc.toml` 里追加 `[[proxies]]` 隧道规则，重启 frpc 容器即可。

## 配置说明

配置文件是安装目录下的 `data/frps.toml`，容器内挂载到 `/etc/frp/frps.toml`。

端口、Dashboard 账号密码、认证密钥这几项默认用环境变量占位符（`bindPort = {{ .Envs.FRPS_BIND_PORT }}` 这种写法）从应用表单读取，所以：

- 在 1Panel 应用详情里点「参数」改端口 → 重启容器，`bindPort` 和端口映射会一起变，不会出现两边对不上导致连不通的情况。
- 想写死成固定值也可以，直接把那一行改成 `bindPort = 7000` 这样的普通写法。
- 要加 vhostHTTPPort、subDomainHost、端口白名单等高级配置，直接在文件末尾按注释里的示例取消注释填写，改完重启容器。

TLS 证书放在 `data/ssl/`，容器内对应 `/etc/frp/ssl`。

## 注意事项

- **认证密钥必须和 frpc 一致**，否则客户端会一直重连失败。默认值 `change-me-frp-token` 只是占位，正式使用前务必改掉。
- 服务端一旦暴露在公网，Dashboard 端口就会被人扫，**密码不要用弱口令**，也不要把 Dashboard 端口直接开放在公网而不做任何限制（更好的是只让内网或指定 IP 访问）。
- 想给 HTTP 穿透配上 80/443，需要在 compose 里额外映射 `vhostHTTPPort`/`vhostHTTPSPort`，本项目默认没有映射这两个端口。
- 服务端端口同时映射了 TCP 和 UDP：TCP 走 frpc 主连接，UDP 是 QUIC 传输（`quicBindPort` 默认等于 `bindPort`）。不需要 QUIC 可以删掉 UDP 那行。

## 镜像

```
ghcr.nju.edu.cn/sfr97/dh-frps:0.73.0-alpine   # 默认，国内加速
ghcr.io/sfr97/dh-frps:0.73.0-alpine           # 南大镜像不通时改用这个
snowdreamtech/frps:0.73.0-alpine              # 上游原始镜像
```
