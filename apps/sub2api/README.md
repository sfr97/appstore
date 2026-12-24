# Sub2API

Sub2API 是开源的 AI 订阅转 API 网关：把 Claude、OpenAI、Gemini、Grok 等订阅账号统一接入成标准 API，
支持拼车共享与成本分摊，下游可直接用 OpenAI 兼容协议调用。

- 上游仓库：<https://github.com/Wei-Shaw/sub2api>
- 镜像来源：`weishaw/sub2api`

## 安装前置

Sub2API 自身不内置数据库，启动前需要准备好：

1. **PostgreSQL**（建议 15 及以上）。先在 1Panel 应用商店安装 PostgreSQL，并建库 `sub2api`。
2. **Redis**（建议 7 及以上）。同样先用 1Panel 安装 Redis。

安装本应用时把两个连接串填进表单：

- `DATABASE_URL`：`postgres://用户:密码@主机:5432/sub2api?sslmode=disable`
- `REDIS_URL`：`redis://主机:6379`

容器在 `1panel-network` 内，主机名可以直接写容器名（如 `1panel-postgresql`、`1panel-redis`）。

## 端口与环境变量

| 变量 | 说明 | 必填 | 默认 |
|------|------|------|------|
| `PANEL_APP_PORT_HTTP` | 对外端口，容器内固定 8080 | 是 | 8080 |
| `DATABASE_URL` | PostgreSQL 连接串 | 是 | - |
| `REDIS_URL` | Redis 连接串 | 是 | - |
| `TZ` | 时区 | 是 | Asia/Shanghai |

应用启动时会自动执行数据库迁移；若 PostgreSQL 还在恢复中，它会带退避重试直到数据库可用。

## 版本与镜像来源

保留上游最近 3 个版本（`0.2.30` ~ `0.2.32`）。

`docker-compose.yml` 的主体配置来自上游 Docker Hub 说明，只把 image 换成本仓库转存的
`ghcr.io/sfr97/dh-sub2api`，国内走南京大学代理 `ghcr.nju.edu.cn` 拉取；南大不通时把主 image
换注释里的 `ghcr.io` 那行即可。原镜像支持 `linux/amd64` 与 `linux/arm64`。
