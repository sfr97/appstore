# Next Whois

基于 Next.js 的现代化 WHOIS / RDAP 查询工具，单容器运行，不需要数据库。

## 产品介绍

Next Whois 把一个「查域名 / IP / ASN」的动作做成了一个干净的网页：输入框里敲域名、IPv4、IPv6、ASN 号（如 `AS15169`）或 CIDR 网段，回车就能拿到结果。查询走 RDAP 优先、WHOIS 兜底的双通道，结果按模块分区展示（注册商、创建/到期时间、域名状态、NS、注册人），原始响应收在「原始数据」折叠区里，需要核对时展开即可。

界面是 Shadcn UI + Tailwind 做的响应式布局，手机、平板、桌面都能用，支持深色/浅色主题跟随系统并可手动切换，内置简体中文、繁體中文、English、日本語、한국어、Deutsch、Français、Русский 八种语言，能作为 PWA 装到桌面。本地历史记录会记住查过的目标，可以搜索、筛选，也有键盘快捷键。

除了网页，它还提供开放 API：`GET /api/lookup?query=example.com` 直接返回合并后的 JSON，`/docs` 页面里有交互示例和完整参数说明，方便接到自己的脚本或监控里。

- 支持 Domain / IPv4 / IPv6 / ASN / CIDR，RDAP 优先、WHOIS 兜底
- EPP 状态码带人类可读解释，注册商与 NS 服务商自动显示图标
- 可选的 Redis 服务端缓存与 Moz DA/PA 指标（不配则关闭，不影响使用）
- 动态 OG 图片（`/api/og`），分享出去的链接有预览图

## 部署说明

单容器，镜像 `programzmh/next-whois-ui`（amd64 / arm64），容器内监听 `3000`，安装时只需选一个宿主机端口和时区。上游只发布 `latest` 标签，没有可钉住的版本号，重建容器会自动拉到当时的最新镜像。

数据全部在浏览器本地（历史记录），容器本身无持久化目录，删掉重建不丢配置。

## 可选环境变量

以下都不填也能正常运行：

| 变量 | 作用 | 默认 |
|---|---|---|
| `REDIS_HOST` / `REDIS_PORT` / `REDIS_PASSWORD` / `REDIS_DB` | 启用服务端结果缓存 | 不配即关闭 |
| `REDIS_CACHE_TTL` | 缓存有效期（秒） | `3600` |
| `NEXT_PUBLIC_HISTORY_LIMIT` | 历史记录条数上限，`-1` 不限 | `-1` |
| `NEXT_PUBLIC_MAX_WHOIS_FOLLOW` | 域名 WHOIS 跟随深度 | `0` |
| `MOZ_ACCESS_ID` / `MOZ_SECRET_KEY` | Moz DA/PA/Spam 指标 | 不配即隐藏 |

> `NEXT_PUBLIC_*` 由 Next.js 在构建时内联，运行期改环境变量不会改变已构建的页面；站点标题、描述这类信息请在镜像构建阶段定制。

## 相关链接

- 上游仓库：<https://github.com/zmh-program/next-whois>
- 在线演示：<https://who.zmh.me>
- API 文档：<https://who.zmh.me/docs>
