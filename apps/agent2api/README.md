# Agent2API

AI 路由网关：把自建的 AI 提供商接成一个统一的 OpenAI / Anthropic 兼容接口，单容器运行，浏览器面板管理。

## 产品介绍

Agent2API 解决的是「手里有一堆 AI 账号和接口，但每个客户端都要单独配一遍」这件事。它把这些提供商收进一个网关，对下游只暴露一个地址：`http://<你的地址>:3065/v1`。

面板里可以按优先级编排账号、配负载均衡与会话粘滞、设置 429 时的自动切号，把上游模型映射成自己的别名分组，再按客户端或成员签发权限受限的网关 Key。请求报表统计请求量、成功率、Token 消耗、缓存命中率和 365 天热力图，出了问题能看「请求回放」追踪命中的路由规则。

除了网关，它还管本机 Agent 客户端的连接配置：自动检测 Claude Code、Codex、OpenCode、VS Code Copilot 这类客户端，绑定网关 Key、预览差异后一键应用，并能撤销。

- 统一接口：同时支持 OpenAI Chat / Responses / Images 与 Anthropic Messages 协议
- AI 路由：模型映射、账号优先级、负载均衡、会话粘滞、失败切换
- 网关安全：Key 可分权（限制提供商 / 模型范围 / 并发 / 额度），面板登录带人机验证，未配 Key 时默认拒绝模型请求（fail-closed）
- 出网代理：账号与更新任务可以选择代理池里的出口
- 手机端：浏览器访问 `/m` 即为移动版，可添加到主屏幕当 PWA 用

## 部署说明

单容器，镜像 `aimodcc/agent2api`（amd64 / arm64），容器内监听 `3065`，面板和网关共用这一个端口。安装时只需选一个宿主机端口和时区。

数据全部落在容器内的 `/data`（数据库、加密后的账号凭证、日志、更新备份），已挂到应用目录下的 `data/` 子目录，删容器重建不会丢配置。

装上之后打开 `http://<服务器IP>:<端口>/`，**第一件事就是注册管理员账号**——面板没有默认口令，首次访问的人会被引导创建管理员。如果这台机器对公网开放，装完请立刻注册，或者先在「参数」页填一个 `AGENT2API_PANEL_ENTRY`（6~64 位字母数字，例如 `my-panel-8a3f`）再重建容器，让面板只在这个秘密路径下可达。

反向代理部署时注意：网关接口在 `/v1/*`，面板是其余路径，两者同端口；如果前面挂了 Nginx，把 `AGENT2API_TRUSTED_PROXIES` 设成代理的 IP / CIDR，面板才能拿到真实客户端 IP。

## 常用环境变量

都可以不填，在应用「参数」页追加即可：

| 变量 | 作用 | 默认 |
|---|---|---|
| `AGENT2API_PANEL_ENTRY` | 面板登录安全入口路径，未通过该路径访问返回 404 | 不设，面板直接暴露 |
| `AGENT2API_ADMIN_USER` / `AGENT2API_ADMIN_PASSWORD` | 启动时预置管理员（密码自动转 bcrypt） | 不设，首次访问自行注册 |
| `AGENT2API_PROXY_API_KEY` | 预置一把网关 Key | 不设，面板里创建 |
| `AGENT2API_PROXY_PORT` | 网关监听端口 | `3065` |
| `AGENT2API_TLS_CERT` / `AGENT2API_TLS_KEY` | 同时设置后面板与网关都走 HTTPS | 不设，走 HTTP |
| `AGENT2API_TRUSTED_PROXIES` | 可信反代 IP / CIDR 白名单，逗号分隔 | 留空，不信任转发头 |
| `AGENT2API_ALLOW_NO_KEY` | 置 `1` 关闭 fail-closed，**仅建议纯内网使用** | 关闭 |
| `AGENT2API_IP_WHITELIST` | 全局 IP 白名单（逗号分隔 IP / CIDR） | 不设 |

完整变量清单见上游 `docs/install.md`。

## 相关链接

- 上游仓库：<https://github.com/aimod-cc/Agent2API>
- 官网与文档：<https://agent2api.dev/docs>
- 镜像地址：<https://hub.docker.com/r/aimodcc/agent2api>
