## 产品介绍

**MyIP** 是一个开源的一站式 IP 工具箱，把日常排查网络问题时要用的一堆零散工具收进一个网页：查 IP 归属地与 ASN、测 WebRTC 和 DNS 泄露、测网速与全球延迟、跑 MTR、查 Whois、算子网…… 一条命令即可自建，不必依赖第三方在线站。

- 上游项目：https://github.com/jason5ng32/MyIP
- 官方文档：https://docs.ipcheck.ing
- 镜像地址：`ghcr.io/sfr97/dh-myip`（国内可换 `ghcr.nju.edu.cn/sfr97/dh-myip`；上游 `jason5ng32/myip`，tag 带 `v` 前缀，如 `v8.2.0`）
- 在线体验：https://ipcheck.ing
- 默认端口：18966

## 主要功能

**IP 与身份**
- **IP 卡片**：从多个互相独立的来源并列检测 IPv4/IPv6，显示国家、地区、城市、ASN、组织与当地时区
- **IP 查询**：查询任意 IP 的同样详细信息
- **快照记录**：每次打开首页自动保存测试结果快照，可像代码 diff 一样对比两份，数据只存在浏览器里
- **浏览器指纹**：用多种方式计算指纹，并说明是什么让你变得可被识别

**泄露与隐私**
- **WebRTC 检测**：揭示 WebRTC 连接暴露的 IP，以及浏览器是否开启隐私强化
- **DNS 泄露测试**：展示实际在解析你请求的 DNS 出口，评估 VPN/代理下的泄露风险
- **广告与跟踪屏蔽检测**：检查拦截器、浏览器、DNS 过滤、VPN 或路由器实际拦住了什么
- **安全检查清单**：覆盖 12 个领域共 258 项，进度存在浏览器中

**网络测试**
- **网络连通性**：最多 60 个自选网站多轮测延迟，含精选导入列表
- **网速测试**：基于边缘网络测下载、上传与延迟
- **全球延迟测试**：从 Globalping 全球探针 ping 目标
- **MTR 测试**：从全球探针发起 MTR，查看数据包实际路由
- **封锁测试**：展示网站在全球哪些地方被封锁、用什么手段
- **分流测试**：验证代理软件规则配置是否符合预期

**查询与基础设施**
- **DNS 解析**：多解析器同时解析并按国家分组，便于发现劫持或污染
- **Whois / MAC 查询 / IP 计算器**：域名、IP、AS 号查询；网卡厂商识别；子网计算与进制转换
- **IP 批量查询**：粘贴 IP 列表或 Nginx/Apache/防火墙/CDN 原始日志批量查询
- **ASN 档案**：注册信息、全球排名、流量构成、宣告前缀与 RPKI 状态、上下游拓扑

**平台能力**
- 诊断报告分享（可生成会过期的只读链接）、curl 命令行 API、暗黑模式、PWA、快捷键、多语言

## ⚠️ 使用前必读：两个必需配置

这两项不配会导致装完用不了，**不是可选项**。

### 1. MaxMind 凭证（必需）

IP 归属地与 ASN 查询依赖 MaxMind GeoLite2 离线数据库。**不填时 MaxMind 数据源会返回 503**，IP 卡片无法显示地理位置。

凭证免费申请：

1. 注册 https://www.maxmind.com/en/geolite2/signup
2. 登录后进入「Manage License Keys」生成密钥
3. 在 1Panel 应用参数里填入 `MaxMind 账户 ID` 与 `MaxMind 许可证密钥`

首次启动会自动下载 GeoLite2 数据集（数百 MB），需要几分钟，期间相关接口返回 503 属正常。

### 2. ALLOWED_DOMAINS（用真实域名时必需）

这是后端 API 的主机名白名单。**用域名访问而不配置时，所有请求会收到 403**。

- 直接 IP + 端口访问：可以留空
- 用域名或反代访问：必须填写，逗号分隔，**不带协议头**

```
ip.example.com,dns.example.com
```

## 使用说明

安装完成后访问：

```
http://<服务器IP>:<网页端口>/
```

默认端口 **18966**。

### 端口说明

容器内跑两个 Node 进程：`frontend-server.js` 监听 **18966**，`backend-server.js` 监听 **11966**。镜像只 `EXPOSE 18966`，前端会把 `/api` 代理给后端。

**所以只需要映射 18966**，11966 不需要也不应该暴露到宿主机。

| 端口 | 用途 | 本包 |
| --- | --- | --- |
| 18966（容器内） | 网页 UI + API 入口 | 映射到宿主机，默认 18966 |
| 11966（容器内） | 后端 API | **不映射**，仅容器内部可达 |

## 数据与备份

离线数据集写在代码目录旁边（`/app/common/<name>-db`），不是 `/app/data`。本包已把五个目录绑出来持久化：

| 宿主机路径 | 容器路径 | 内容 |
| --- | --- | --- |
| `datasets/maxmind-db/` | `/app/common/maxmind-db` | MaxMind GeoLite2 |
| `datasets/as-org-db/` | `/app/common/as-org-db` | AS 组织库 |
| `datasets/as-rel-db/` | `/app/common/as-rel-db` | AS 关系库 |
| `datasets/oui-db/` | `/app/common/oui-db` | MAC 厂商库 |
| `datasets/peeringdb-db/` | `/app/common/peeringdb-db` | PeeringDB |

**这样做的意义**：数据集有数百 MB，绑出来之后重建容器不用重新下载。应用本身无其他持久化状态 —— 快照、清单进度都存浏览器。

## 注意事项

- **镜像 tag 带 `v` 前缀**。`8.2.0` 不存在，必须写 `v8.2.0`。
- **数据集每天自动更新**，由 `DATASET_UPDATE_CRON` 控制（默认 `30 4 * * *`，容器本地时间）。不想自动更新就把 `DATASET_AUTO_UPDATE` 设为 `false`。
- **首启较慢**。要下载 MaxMind、CAIDA、PeeringDB 等多个数据集，期间部分功能不可用属正常，不是故障。
- 容器以 `root` 运行（镜像未声明 USER），`stdin_open` + `tty` 是上游 compose 的原始要求。
- 若要用反代并启用诊断报告分享，还需额外配置 `CLOUDFLARE_API_KEY` / `CLOUDFLARE_ACCOUNT_ID` / `CLOUDFLARE_KV_NAMESPACE_ID`（KV 存储需 Edit 权限）。这些字段本包未暴露为表单，需要手工改 compose 的 `environment`。