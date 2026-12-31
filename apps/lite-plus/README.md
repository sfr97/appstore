## 产品介绍

**Lite-Plus** 是从 [Lite](https://github.com/nuomiiiii/Lite) 独立出来的自托管监控与节点管理面板。服务端提供 Web 后台，配套 [Lite-Plus-agent](https://github.com/nuomiiiii/Lite-Plus-agent) 采集节点状态、探测延迟和回程线路；管理员授权后可远程终端、管理文件、运行任务。在此之上，Lite-Plus 还管理节点上的入站 / 出站 / 路由 / 用户 / 订阅，以及主机入站防火墙。

- 上游仓库：<https://github.com/nuomiiiii/Lite-Plus>
- 使用手册：<https://nuomiiiii.github.io/Lite-document/>
- 镜像来源：`ghcr.io/nuomiiiii/lite-plus`（含 linux/amd64、linux/arm64）

## 主要功能

- **节点监控**：CPU、内存、磁盘、网络、负载、连接数、运行时间、在线状态与实时流量。
- **节点管理**：入站、出站、路由、转发、用户、套餐、证书和订阅，保存后下发到 Agent。入站支持 VLESS / VMess / Trojan / Shadowsocks / HTTP / Hysteria2 / TUIC / AnyTLS，以及 TLS / Reality。
- **主机防火墙**：按服务器管理本机入站规则、禁止 ping、默认拒绝；Linux 支持 nft / iptables / ufw / firewalld，Windows 走系统防火墙。
- **服务防护**：按路径扫描、请求频率、SSH 密码试错封禁来源 IP，可只观察或设白名单。
- **仪表盘与成本中心**：预制布局与模块排序、实时与历史刷新、流量排行、每日明细、续费日历、多币种费用汇总。
- **延迟与回程**：IPv4/IPv6 探测、历史曲线、丢包与抖动、电信 / 移动 / 联通回程识别。
- **通知**：离线、负载、延迟丢包、流量告警，以及日 / 周 / 月流量报告，可同时发多路渠道。
- **远程管理**：多会话 Web 终端、文件管理、命令剪贴板、远程任务与定时任务。单次最长 6 小时，空闲 30 分钟结束。
- **MCP 代理**：AI 客户端接入、按节点授权、可选长期授权、操作记录与撤销。
- **接入与安全**：管理员登录、双因素认证、通行密钥、会话管理、内置 HTTPS、反向代理与 Cloudflare Tunnel。
- **外观**：系统 UI 与公开主题独立，电脑端列表、手机端卡片，简体中文 / 繁体中文 / 英文 / 日文。

## 安装说明

- 默认 HTTP 端口 **28777**、HTTPS 端口 **37888**；HTTPS 在后台启用前不生效，端口提前映射好，之后开启无需重建容器。
- 数据目录为容器内 `/app/data`，SQLite 数据库、指标库、主题和生成的密钥都在这里，**升级前务必备份**。
- 镜像内已内置 `LITE_DEPLOYMENT=docker`，应用内在线自更新保持关闭，升级请用本商店的新版本重建容器。
- 配套 Agent 为 [0.2.2.3](https://github.com/nuomiiiii/Lite-Plus-agent/releases/tag/0.2.2.3)：先在后台添加节点，再打开「节点配置 → 部署指令」，把完整命令复制到目标服务器执行。
- 远程终端、文件管理和远程执行需要同时开启 Lite-Plus「系统设置 → 通用 → 允许远程管理」与 Agent 本地 `--enable-remote-control`，新安装默认关闭。

## 从 Lite 升级

已有 `/opt/lite` 的 Lite 实例可在安装脚本里选「升级」，监听端口按原值保留；Docker 部署时把数据目录继续挂到 `/app/data` 即可复用原有数据。
