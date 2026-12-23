## 产品介绍

**Freebie Radar** 是一个自托管的「白嫖 / 福利 / 资讯」聚合雷达。它定时采集 100+ 个来源，用 AI 做二审把假福利筛掉，再按获取方式（抽奖、试用、推广）分级隔离，并可通过 Telegram 即时推送。

- 上游项目：https://github.com/ZiChuanLan/freebie-radar
- 镜像：`ghcr.io/sfr97/dh-freebie-radar`（国内可换 `ghcr.nju.edu.cn/sfr97/dh-freebie-radar`；上游 `zichuanlan/freebie-radar`，tag 为 `latest` / `v1.15.0` / git 短 SHA）
- 授权：MIT
- 默认端口：8788

## 主要功能

- **多源采集**：内置 116 个数据源，按 `COLLECT_CRON` 定时采集（默认每 2 小时）
- **AI 二审**：调用兼容 Chat Completions / Responses 的接口，过滤虚假福利
- **分级隔离**：抽奖、试用、推广类目分开，避免推广信息混进真福利
- **Telegram 推送**：即时 / 攒批 / 日报三种模式
- **Web 管理**：数据源运维、条目管理、AI 引擎热配置、推送配置
- **登录态站点回传**：配合 `scripts/pw-collect.mjs` 采集知乎 / 小红书 / 小黑盒
- **可选公开站**：接入 LINUX DO 或 GitHub OAuth 后变多用户站，个人状态按用户隔离

## 使用说明

安装完成后访问：

```
http://<服务器IP>:<网页端口>/
```

默认端口 **8788**。

### ⚠️ 管理密码（ADMIN_TOKEN）

管理区（推送 / AI / 数据源运维 / 条目标记）需要这个口令。

- **不填**：仅在非生产自托管场景下开放管理区；公开站及 `production` 下管理区**锁定**
- **建议填**：24 位左右随机串，装的时候填进表单，或装完改 `.env` 后重启

生成一个随机串：

```bash
head -c 24 /dev/urandom | base64 | tr -d '/+=' | head -c 24
```

### ⚠️ 端口绑定与上游默认值的差异（重要）

上游 compose 默认 **`127.0.0.1:8788`**，也就是**只听回环，不对外暴露**，这是有意的安全设计（配合反向代理使用）。

本包改成了 **`0.0.0.0:8788`**，否则你在 1Panel 里点「跳转」或从局域网访问都会连不上。

| 方案 | 适用场景 |
|---|---|
| **本包默认 `0.0.0.0`** | 想直接 IP + 端口访问（1Panel 面板常用） |
| 改回 `127.0.0.1` | 有反向代理、或只想本机访问 |

改回只绑回环：编辑 `docker-compose.yml` 的 `ports`，把 `0.0.0.0` 换成 `127.0.0.1`，再重建容器。

**安全提醒**：绑 `0.0.0.0` 且不设 `ADMIN_TOKEN` 时，管理区对局域网开放。生产环境务必设置管理密码，或用反代加访问控制。

### 可选：采集 Cloudflare 站点

要采集 LINUX DO 等带 Cloudflare 护盾的站点，需要额外的 FlareSolverr 容器。本包**未内置**（上游用 compose profile 实现，1Panel 应用不好表达）。

需要时自行加一个服务：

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

然后在 `radar` 服务的 `environment` 里加 `FLARESOLVERR_URL: http://${CONTAINER_NAME}-flaresolverr:8191`。

## 数据与备份

| 宿主机路径 | 容器路径 | 内容 |
|---|---|---|
| `data/` | `/data` | SQLite 数据库 `radar.db` 及运行状态 |

**备份 `data/` 目录即可完整恢复。** 上游说明升级会自动完成数据库迁移，数据不丢。

## 注意事项

- **镜像体积**：基于 `node:24-alpine`，常驻内存约 80–100 MiB，本包限制 256m
- **安全加固**：已按上游保留 `no-new-privileges` 与 `cap_drop: ALL`
- **首启较慢**：要初始化 116 个数据源并建表，等健康检查通过再访问
- **生产建议固定版本**：用 `v1.1.14` 这类版本 tag 而不是 `latest`，便于回滚
- 采集在国内网络可能受阻，可在 `.env` 里配 `HTTP_PROXY` / `HTTPS_PROXY`
- 上述 env 变量（代理、Telegram、AI、OAuth 等）本包**未做成表单**，写在 `docker-compose.yml` 的 `environment` 里，或挂载 `.env` 文件