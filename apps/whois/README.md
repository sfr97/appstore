## 产品介绍

**Whois** 是 Go 写的域名/A IP/ASN 查询服务，把传统的 whois 命令行和国际 RDAP 协议包成一个 HTTP 接口：一个 GET 请求就返回结构化 JSON。域名、IPv4/v6（含 CIDR 前缀）、ASN 都能查，中文域名会自动转 Punycode。

这是个纯 API 服务，**没有网页界面**，浏览器打开就是一个 JSON 响应，这是设计如此。

## 主要功能

- **一个 URL 出结果**：`GET /example.com`、`GET /ip/192.0.2.1`、`GET /autnum/205794`
- **RDAP 优先、WHOIS 兜底**：启动时拉 IANA 的 RDAP 服务器列表，ccTLD 未适配时回退查 43 端口
- **缓存**：默认内存缓存（可选 Redis），成功响应带 `X-Cache: HIT/MISS` 和 `Cache-Control`
- **API 密钥**：填了 `WHOIS_AUTH_KEYS` 后除健康检查外的端点都要密钥
- **可观测**：`/health`、`/ready`、`/info`、`/metrics`、`/openapi.json`
- **批量与 MCP**：`POST /batch`（默认关闭）、`POST /mcp` 给 AI 助手接

## 使用说明

浏览器直接访问就能查：

```
http://<服务器IP>:<服务端口>/example.com
http://<服务器IP>:<服务端口>/ip/8.8.8.8
```

命令行：

```bash
curl http://<服务器IP>:<服务端口>/example.com
curl -H "Authorization: Bearer <你的密钥>" http://<服务器IP>:<服务端口>/ip/1.1.1.1
```

类型化路径（`/domain/` `/ip/` `/autnum/`）类型不匹配会直接 400，适合程序调用。完整接口定义见 `GET /openapi.json`，可直接导入 Postman。

## 配置项

全部通过环境变量覆盖，面板里改完重启容器即可：

| 变量 | 作用 | 默认 |
|---|---|---|
| `WHOIS_RATE_LIMIT` | 最大并发处理请求数 | 60 |
| `WHOIS_REDIS_ADDR` | Redis 地址，**留空只用内存缓存** | 空 |
| `WHOIS_AUTH_KEYS` | API 密钥，逗号分隔；留空则完全开放 | 空 |
| `WHOIS_LOG_LEVEL` | debug / info / warn / error | info |
| `WHOIS_BOOTSTRAP_INTERVAL` | RDAP 服务器列表刷新间隔（秒） | 86400 |
| `WHOIS_BATCH_ENABLED` | 批量查询端点 | false |

## 注意事项

- **别裸奔**：默认没有任何鉴权，公开到公网前建议填 `WHOIS_AUTH_KEYS`
- **限流口径**：`WHOIS_RATE_LIMIT` 限的是并发，不是单个调用方的频率。要防刷得在 Nginx / OpenResty 那一层限流，或者用配置文件给每个 key 单独设 `rateLimit`
- **批量接口**：开放实例开批量等于帮别人放大请求打注册局，默认关闭是有意的
- `?raw=1` 会原样返回注册局公开的 WHOIS 原文，其中可能含个人信息，注意合规
