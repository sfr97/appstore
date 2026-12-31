# Sub2API

## 产品介绍

Sub2API 是开源的 AI 订阅转 API 网关：把 Claude、OpenAI、Gemini、Grok 等订阅账号统一接入成标准 API，
支持拼车共享与成本分摊，下游可直接用 OpenAI 兼容协议调用。

- 上游仓库：<https://github.com/Wei-Shaw/sub2api>
- 镜像来源：`weishaw/sub2api`

## 安装前置

Sub2API 需要 PostgreSQL 和 Redis，安装时直接在表单里选已经装好的服务即可：

1. 先在 1Panel 应用商店安装 **PostgreSQL**（建议 15 及以上）。
2. 同样安装 **Redis**（建议 7 及以上）。

安装本应用时，「数据库服务」选 PostgreSQL、「Redis 服务」选已装的 Redis；数据库名、用户、
密码都是由 1Panel 生成并自动注入的（表单里带「随机」标记），不需要自己拼连接串。

## 表单字段

| 字段 | 说明 | 默认 |
|------|------|------|
| 数据库服务 | 选择已安装的 PostgreSQL | PostgreSQL |
| 数据库名 / 用户 / 密码 | 由 1Panel 随机生成并注入 | sub2api |
| Redis 服务 | 选择已安装的 Redis | - |
| 端口 | 对外端口，容器内固定 8080 | 8080 |
| 服务模式 | `release` 或 `debug` | release |
| 运行模式 | `standard` 完整 SaaS；`simple` 内部自用，跳过计费/余额校验 | standard |
| 管理员邮箱 / 密码 | 首个管理员账号；密码 8-72 位 | - |
| JWT 密钥 | 登录态签名密钥，随机生成。<br>**留空或每次变化会导致重启后所有用户掉登录** | 随机 |
| TOTP 加密密钥 | 双因素认证密钥加密用，随机生成。<br>**变化会导致已有 2FA 配置失效** | 随机 |
| 时区 | 容器时区 | Asia/Shanghai |
| GitHub 代理 | 在线更新与定价数据拉取用，可留空直连 | 空 |

应用启动时会自动执行数据库迁移（`AUTO_SETUP=true`），不需要额外跑安装向导；数据持久化在
`./data`（含自动生成的 `config.yaml` 与日志）。

## 版本与镜像来源

保留上游最近 3 个版本（`0.2.30` ~ `0.2.32`）。

`docker-compose.yml` 的主体配置来自上游 Docker Hub 说明，只把 image 换成本仓库转存的
`ghcr.io/sfr97/dh-sub2api`，国内走南京大学代理 `ghcr.nju.edu.cn` 拉取；南大不通时把主 image
换注释里的 `ghcr.io` 那行即可。原镜像支持 `linux/amd64` 与 `linux/arm64`。
