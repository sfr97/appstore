# 1Panel 本地应用包集合

自建的 [1Panel](https://1panel.cn/) 应用商店本地应用包（local apps），按 1Panel
`local` 应用目录规范组织，每个应用目录可直接复制到
`/opt/1panel/resource/apps/local/` 使用。

仓库主站在 **cnb**，并镜像同步到 **Gitee / GitCode / GitHub** 三个平台，内容一致；
内置 cnb 云原生构建定时自动更新（详见 [自动更新](#自动更新每周一-0530)）。

## 仓库地址（平台镜像）

| 平台 | 地址 | 说明 |
|---|---|---|
| cnb（主仓库） | https://cnb.cool/u/sfr97/appstore | 自动更新与构建在此运行 |
| Gitee | https://gitee.com/fr97/appstore | 国内镜像，raw 可直接下载 |
| GitCode | https://gitcode.com/fr97/appstore | 国内镜像，匿名可克隆（不支持 raw 直出，需 clone） |
| GitHub | https://github.com/sfr97/appstore | 海外镜像，公开可 clone / raw 下载 |

> cnb 的网页地址现在是 `https://cnb.cool/u/sfr97/appstore`（带 `/u/` 前缀）。
> **git 克隆仍用不带 `/u/` 的形式**：`https://cnb.cool/sfr97/appstore.git`
> —— `/u/` 形式对 git 请求返回 400，实测不可克隆。

---

## 目录

- 环境要求
- 安装教程（推荐：一键脚本）
- 安装后在 1Panel 面板里启用
- 安装单个应用 / 选择版本
- 手动安装（不想用脚本）
- 更新
- 卸载
- 目录结构
- 常见问题
- 应用清单
- 重要说明
- 安全提示
- 许可
- 自动更新（每周一 05:30，cnb 定时工作流）
- 已知限制

---

## 环境要求

| 项目 | 要求 |
|---|---|
| 系统 | Linux（amd64 / arm64 均可；Debian、Ubuntu、CentOS、Rocky、Alpine 等常见发行版都可用） |
| 1Panel | 已安装并正常运行，且存在本地应用目录：默认 `/opt/1panel/resource/apps/local` |
| 权限 | `root`（全程用 `sudo` 执行；脚本会写入 1Panel 的目录） |
| 依赖 | `bash`、`curl`、`git`。缺 `git` 时先安装：`apt install -y git` / `yum install -y git` / `apk add git` |
| 网络 | 能访问 **cnb / Gitee / GitCode / GitHub 任意一个**（脚本会自动切换）；能拉取 Docker Hub 与 `ghcr.io` 的镜像 |
| 磁盘 | 仓库本身约 2.5 MB；每个应用的镜像几十 MB 到数百 MB，按需预留 |

> 1Panel 不在 `/opt` 时不用改脚本，执行时加环境变量即可：
> `APP_LOCAL_DIR=/你的路径/1panel/resource/apps/local`。

---

## 安装教程（推荐：一键脚本）

一键脚本会做四件事：**克隆仓库 → 把 `apps/` 下的应用复制到本地应用目录 →
标记归属（`.repo-source`）→ 提示你去面板刷新**。重复执行是增量更新，不会重复下载。

### 第 0 步：选一个平台

| 平台 | 仓库地址 | 支持 `curl \| bash` | 说明 |
|---|---|---|---|
| cnb（主仓库） | https://cnb.cool/u/sfr97/appstore | ❌ 需 clone | 自动更新与构建在此运行 |
| Gitee | https://gitee.com/fr97/appstore | ✅ 是 | 国内较快，raw 可直接下载 |
| GitCode | https://gitcode.com/fr97/appstore | ❌ 需 clone | 国内较快，匿名可克隆 |
| GitHub | https://github.com/sfr97/appstore | ✅ 是 | 海外访问快，raw 可直接下载 |

> 各平台仓库内容一致，装哪个都一样。国内机器优先 Gitee / GitCode。
> 表格里是网页地址；cnb 克隆时**去掉 `/u/`**，即 `https://cnb.cool/sfr97/appstore.git`。

### 第 1 步：执行安装命令

**cnb（主仓库，先 clone 再执行）**

```bash
rm -rf /tmp/1p-apps && git clone --depth 1 https://cnb.cool/sfr97/appstore.git /tmp/1p-apps
sudo bash /tmp/1p-apps/install.sh
```

**Gitee（一行命令）**

```bash
sudo bash -c "$(curl -fsSL https://gitee.com/fr97/appstore/raw/main/install.sh)"
```

**GitCode（先 clone 再执行）**

```bash
rm -rf /tmp/1p-apps && git clone --depth 1 https://gitcode.com/fr97/appstore.git /tmp/1p-apps
sudo bash /tmp/1p-apps/install.sh
```

**GitHub（一行命令）**

```bash
sudo bash -c "$(curl -fsSL https://github.com/sfr97/appstore/raw/main/install.sh)"
```

> **为什么 Gitee 能 `curl | bash`，cnb / GitCode 要先 clone**
> GitCode 的 raw 地址（`raw.gitcode.com`）直接回 403「暂不支持预览」，拿不到文件内容；
> cnb 也不提供可直接喂给 `bash` 的 raw 文本。把 HTML 喂给 `bash` 会报
> `Argument list too long` 或 `invalid option name pipefail`，所以这两个源必须
> **先 clone 再执行**。
>
> **Gitee / GitHub 那条命令内部走的是哪个源？** 安装脚本克隆仓库时按
> **GitCode → Gitee → GitHub** 顺序尝试，失败自动换下一个，国内优先命中。

### 第 2 步：看懂脚本输出

正常执行大概长这样（应用数量以实际为准）：

```text
═══════════════════════════════════════
  1Panel 本地应用一键安装
═══════════════════════════════════════

[信息] 本地应用目录：/opt/1panel/resource/apps/local
[信息] 工作目录：    /opt/1panel/appstore-sync
[信息] 克隆 https://gitcode.com/fr97/appstore.git
[成功] 克隆成功

[成功] 新安装 26 个，更新 0 个，无变化 0 个

[成功] 本地应用目录目前共 26 个应用

面板里的下一步（必须手动，脚本无法操作面板 UI）：
  1. 应用商店 → 右上角「更多」→ 选「本地」
  2. 点「更新应用列表」
  3. 看到应用后按需安装

        工作副本在 /opt/1panel/appstore-sync/repo，下次执行自动 git pull 增量更新。
```

三种计数含义：

| 输出 | 含义 |
|---|---|
| `新安装 N 个` | 本次首次复制进本地应用目录的应用 |
| `更新 N 个` | 之前装过、内容有变化，已备份旧目录后替换 |
| `无变化 N 个` | 内容完全一致，跳过（幂等） |
| `跳过 N 个同名应用` | 目录里已有同名应用但**不是本仓库装的**（官方/其他商店/你手动放的），脚本绝不覆盖 |

脚本到此结束。**下一步是去面板里启用**，见下一节。

### 脚本参数（可选）

| 变量 / 参数 | 默认值 | 作用 |
|---|---|---|
| `APP_LOCAL_DIR` | `/opt/1panel/resource/apps/local` | 1Panel 本地应用目录；装在别处时覆盖 |
| `WORK_DIR` | `/opt/1panel/appstore-sync` | 工作目录：常驻一份 git 副本，以及更新前的备份 `backup/` |
| `GIT_TOKEN` | 空 | 从私有 fork 安装时注入访问令牌 |
| `SKIP_ROOT_CHECK` | `0` | 设为 `1` 跳过 root 检查（仅调试用） |

用法示例：

```bash
# 1Panel 装在 /data 下
sudo APP_LOCAL_DIR=/data/1panel/resource/apps/local \
  bash -c "$(curl -fsSL https://gitee.com/fr97/appstore/raw/main/install.sh)"

# 从私有仓库安装（cnb 私有仓带令牌，把 GIT_TOKEN 换成你自己的访问令牌）
sudo GIT_TOKEN=<你的cnb访问令牌> \
  bash -c "$(curl -fsSL https://gitee.com/fr97/appstore/raw/main/install.sh)"
```

### 重复执行 = 更新

脚本可在任何时候重跑：

- 工作目录里已有副本时，先 `git pull --ff-only`，失败才重新克隆；
- 只有内容变化的应用才会被替换，旧目录备份到
  `/opt/1panel/appstore-sync/backup/<app key>`；
- 更新**只改应用商店的资源目录**，不会动已经安装运行的实例（升级见 [更新](#更新)）。

---

## 安装后在 1Panel 面板里启用

脚本只负责把应用包放进目录，**面板 UI 必须手动操作**（1Panel 没有开放的接口）：

1. 登录 1Panel，进入「应用商店」（部分版本菜单名为「应用」）；
2. 点右上角「更多」（或「…」）；
3. 选择「本地」；
4. 点「更新应用列表」；
5. 列表刷新后，本仓库的应用就会出现在「本地应用」分类里。

> 看不到应用时，先确认 `ls /opt/1panel/resource/apps/local` 里确实有新目录，
> 再点一次「更新应用列表」；仍不行就重启一次 1Panel：`1pctl restart`。

---

## 安装单个应用 / 选择版本

进入「应用商店 → 本地」，点开某个应用：

1. **版本**：应用详情页会列出该应用目录下的所有版本子目录（例如 Dozzle 的
   `11.5.0`、Cloudreve 的 `4.19.7` ~ `4.34.0`），选你要装的版本；
2. **表单**：端口、时区、密码等字段由版本目录里的 `data.yml` 生成，按需修改；
3. **端口**：默认端口若已被占用（1Panel 会提示冲突），改成空闲端口即可；
4. **安装**：点「安装」，1Panel 会拉镜像并 `docker compose up`；
5. **访问**：安装完成后在「已安装」里可以看到访问地址。

只想装某一个应用、不想要全部 26 个？用 [手动安装](#手动安装不想用脚本) 里的
「只复制一个目录」方式即可。

---

## 手动安装（不想用脚本）

### 方式 A：全部安装

```bash
git clone https://cnb.cool/sfr97/appstore.git   # cnb（主仓库）
git clone https://gitee.com/fr97/appstore.git     # Gitee
git clone https://gitcode.com/fr97/appstore.git  # GitCode
git clone https://github.com/sfr97/appstore.git   # GitHub

cd appstore

sudo mkdir -p /opt/1panel/resource/apps/local
sudo cp -r apps/* /opt/1panel/resource/apps/local/
# 然后在 1Panel「应用商店」→ 更多 → 本地，点「更新应用列表」
```

### 方式 B：只装一个应用

```bash
cd appstore
sudo cp -r apps/dozzle /opt/1panel/resource/apps/local/
# 再去面板刷新本地应用列表
```

### 方式 C：只装某个版本（自己裁剪版本目录）

```bash
cd appstore
# 以 cloudreve-new 为例：只保留 4.32.0 与 4.34.0 两个版本，其余版本目录删掉
cd apps/cloudreve-new
find . -maxdepth 1 -type d -name '4.*' ! -name '4.32.0' ! -name '4.34.0' -exec rm -rf {} +
cd ../..
sudo cp -r apps/cloudreve-new /opt/1panel/resource/apps/local/
```

> 手动复制的目录**没有** `.repo-source` 标记，所以 `uninstall.sh` 不会删除它们；
> 之后想交给脚本管理，重新跑一次 `install.sh` 即可（内容一致会被识别为「无变化」并补上标记）。

---

## 更新

### 更新应用商店里的资源目录（脚本方式）

重跑安装命令即可，脚本会 `git pull` 增量更新并把有变化的包替换进本地应用目录：

```bash
sudo bash -c "$(curl -fsSL https://gitee.com/fr97/appstore/raw/main/install.sh)"
```

### 把「已安装」的应用升级到新版本

资源目录更新后，**已安装实例不会自动升级**，按下面的步骤操作：

1. 面板「应用商店 → 本地」→「更新应用列表」；
2. 打开该应用详情，选择更新的版本目录；
3. 点「升级」（应用级 `data.yml` 里 `crossVersionUpdate` 控制是否允许跨版本升级）；
4. 数据目录（`./data`、命名卷）会沿用，升级前建议先备份。

> 仓库每周一 05:30 会自动把上游新版本生成为新的版本目录（跨大版本默认只报告），
> 详见 [自动更新](#自动更新每周一-0530)。

---

## 卸载

### 脚本卸载（只删本仓库装的应用）

```bash
# 下载卸载脚本（Gitee raw）
curl -fsSL https://gitee.com/fr97/appstore/raw/main/uninstall.sh -o /tmp/uninstall.sh

# 先看看会删什么（不实际删除）
sudo bash /tmp/uninstall.sh --dry-run

# 确认后真正卸载
sudo bash /tmp/uninstall.sh
```

GitCode 源则先 clone，再执行
`sudo bash /tmp/1p-apps/uninstall.sh --dry-run`。

**卸载行为**

- 只删除带 `.repo-source` 标记的目录（即 `install.sh` 装进来的）
- **不会碰**官方应用、其他第三方商店的应用，或你手动复制进去的目录
- 执行前会列出待删清单并让你输入 `yes` 确认
- 支持 `--dry-run` 只看不删
- 删除应用目录**不影响**已安装运行中的容器与数据卷；要清数据需自行卸载容器并删卷

### 手动卸载

```bash
sudo rm -rf /opt/1panel/resource/apps/local/dozzle
# 再到面板「更新应用列表」
```

### 已安装实例卸载失败 / `.env` 丢失

1Panel 的卸载依赖安装实例目录里的 `.env` 与 `scripts/uninstall.sh`。如果这些文件
丢失，卸载会报错。仓库附带 `repair-installed.sh` 修复：

```bash
# 默认 dry run，只打印计划
sudo bash repair-installed.sh

# 实际写入（重建缺失的 .env、把最新 scripts/ 复制进实例）
sudo bash repair-installed.sh --apply

# 只处理某个应用 / 只重建 .env
sudo bash repair-installed.sh --apply --app cloudreve-new
sudo bash repair-installed.sh --apply --env-only
```

---

## 目录结构

```
apps/<key>/
  logo.png                  300x300 应用图标
  README.md / README_en.md  中英文说明
  data.yml                  应用元数据（10 种语言、标签、类型、官网等）
  <version>/                版本目录（与镜像 tag 对应，1Panel 把它识别为一个可选版本）
    data.yml                安装表单字段（envKey / 类型 / 校验规则）
    docker-compose.yml      编排
    data/ 或 config/        数据目录占位
    scripts/init.sh         部分应用需要的初始化脚本
```

两级 `data.yml` 的区别（容易混淆）：

| 文件 | 作用 |
|---|---|
| `apps/<key>/data.yml` | **应用级元数据**：`key`、`name`、标签、10 种语言描述、类型、官网等，整个应用共用一份 |
| `apps/<key>/<version>/data.yml` | **版本级表单**：安装页面上要填的端口、密码、时区等字段；即使没有表单也必须存在 `formFields` |

---

## 常见问题

**1. 提示「找不到 1Panel 本地应用目录」**

1Panel 不在 `/opt`。先找目录再带路径重跑：

```bash
find / -type d -path '*/resource/apps/local' 2>/dev/null | head -5
sudo APP_LOCAL_DIR=/实际路径 bash -c "$(curl -fsSL https://gitee.com/fr97/appstore/raw/main/install.sh)"
```

**2. 提示「缺少 git」**

```bash
apt install -y git     # Debian / Ubuntu
yum install -y git     # CentOS / Rocky / Alma
apk add git            # Alpine
```

**3. 执行后满屏 HTML / 报 `Argument list too long` / `invalid option name pipefail`**

用了 GitCode 的 raw 地址。GitCode 不支持 raw 直出，改为 clone 再执行：

```bash
rm -rf /tmp/1p-apps && git clone --depth 1 https://gitcode.com/fr97/appstore.git /tmp/1p-apps
sudo bash /tmp/1p-apps/install.sh
```

**4. 三个源都克隆失败**

- 检查网络/DNS：`curl -I https://gitee.com`、`curl -I https://gitcode.com`、`curl -I https://github.com`；
- 私有 fork 需要令牌：`sudo GIT_TOKEN=xxx bash -c "…"`；
- 也可以手动 clone 后用方式 A 复制。

**5. 面板里看不到应用**

按顺序排查：目录里是否有应用（`ls /opt/1panel/resource/apps/local`）→ 是否切到「本地」
分类 → 是否点了「更新应用列表」→ `1pctl restart` 重启面板。

**6. 提示跳过若干同名应用**

说明本地目录里已有同名应用且不是本仓库装的（官方商店/其他第三方/手动复制）。
脚本**不会覆盖**，如需替换请先手动删除对应目录再重跑。

**7. 应用安装失败**

| 现象 | 排查 |
|---|---|
| 拉镜像超时 | 国内网络需要镜像加速，或把 compose 里的 `ghcr.io/...` 换成注释里的 `ghcr.nju.edu.cn/...` |
| 端口被占用 | 表单里换一个空闲端口 |
| `no matching manifest for linux/arm64` | 该镜像没有 arm64 版本，换 amd64 机器或换应用 |
| 容器反复重启 | 看「已安装 → 日志」，常见于数据目录权限、必填环境变量没填 |

**8. 升级/切版本后数据还在吗**

数据在版本目录的 `./data`（或命名卷）里。1Panel 升级时沿用安装实例的数据目录，
理论上保留；跨大版本升级可能不兼容旧数据，**升级前先备份**。

**9. 卸载应用后容器和数据会删吗**

不会自动删。`uninstall.sh` 只删应用商店的资源目录，不动已安装实例与数据卷。

**10. 国内拉镜像很慢怎么办**

compose 里通常已带一行注释的国内镜像兜底（`ghcr.nju.edu.cn/...`），把 `image:` 那一行
换成它即可；也可以在 1Panel 的容器/镜像设置里配置镜像加速地址。

---

## 应用清单

| 应用 | key | 版本 | 说明 |
|---|---|---|---|
| FastNet 网络诊断 | `fastnet` | latest | 浏览器端网络体检、NAT/IPv6 检测、测速 |
| Pixhelf 相册 | `pixhelf` | 0.3.6 | Rust 自建相册，中文搜索 + 以图搜图 |
| VideoX 聚合视频 | `videox` | 2.1.1 | 多源视频聚合 + 网盘媒体库 |
| MoonTVPlus 影视聚合 | `moontvplus` | 228.0.0 | 多源搜索 + 超分 + 弹幕 + 观影室（双服务） |
| DecoTV 影视聚合 | `decotv` | 1.5.0 | 多音轨 + 投屏 + 私人影库（双服务） |
| MoonTV（LunaTV） | `moontv` | 100.1.3 | 增强版影视聚合（双服务，kvrocks） |
| MoonTV 原版精简 | `moontv-orig` | 4.8.0 | 原版轻量分支（双服务，redis） |
| ruTorrent BT 下载 | `rutorrent` | 3.10-ls122 | BT 下载客户端 |
| Dozzle 日志查看 | `dozzle` | 11.6.7 | Docker 容器日志实时查看 |
| Cloudreve 云盘 | `cloudreve-new` | 4.34.0 | 自建镜像 sfr97/Cloudreve-New |
| Docker Proxy 镜像加速 | `docker-proxy` | 5.1.9 | 多仓库镜像加速 + HubCMD 管理面板（双服务） |
| magpie AI 编程网关 | `magpie` | 0.1.7195 | 多个 AI 套餐汇成一个网关，给 Claude Code / Codex 等换模型（双端口） |
| Next Whois 域名查询 | `next-whois` | latest | WHOIS/RDAP 查询界面，域名 / IPv4 / IPv6 / ASN / CIDR，八语言 |
| Home Assistant 智能家居 | `home-assistant` | 2026.12.4 | 本地智能家居中枢，统一接入设备与自动化 |
| Agent2API AI 路由网关 | `agent2api` | 3.7.10 | 多个 AI 提供商汇成统一接口，模型映射 + 网关密钥 + 请求报表 |
| 云朵备份 | `cloudbak` | 2.4.0 | 微信聊天记录自建备份，浏览器查看（上游已停止维护） |
| IPTV API 直播源 | `iptv-api` | 3.1.0 | 自动采集测速筛选直播源，生成 m3u/txt 播放列表 |
| NginxPulse 日志分析 | `nginxpulse` | 1.6.26 | Nginx 访问日志分析：PV/UV、地区、爬虫、慢请求 |
| MediaGo 视频下载 | `mediago` | 3.6.0 | 浏览器里的视频下载面板（yt-dlp 上千站点 + m3u8 嗅探 + 下载后转码） |
| 百度网盘 | `baidunetdisk` | latest | 浏览器里的百度网盘客户端（VNC 桌面，下载落宿主机目录） |
| 迅雷 | `xunlei` | 3.20.2 / 4.0.0-beta | 远程迅雷下载，网页或用迅雷客户端接管 |
| frps 内网穿透服务端 | `frps` | 0.73.0-alpine | frp 服务端，内置 Dashboard，端口与密钥可在表单改 |
| frpc 内网穿透客户端 | `frpc` | 0.73.0-alpine | frp 客户端，隧道规则写在 data/frpc.toml |
| 其他 | `3x-ui` `danmu-api` `fluxdown` `ghproxy` `hubproxy` `komari` `lite` `lite-plus` `litepan` `oneimg` `pansou` `taosync` `tyopen` | 见各自目录 | — |

> 表中的「版本」是撰写时的最新版本。仓库每周一 05:30 自动同步上游新版本，
> **实际可安装的版本以 `apps/<key>/` 下的版本目录为准**。

## 重要说明

### 关于「历史版本」

每个应用目录下的每个子目录都是一个可选安装的版本，仓库里同时保留多个版本供回滚
（保留规则见「自动更新」一节的版本目录保留策略）。从本仓库第一次 commit 起，每次
更新应用包都会作为一次独立提交进入 git 历史，可以用 `git log apps/<key>` 查看演进：

```bash
git log --oneline -- apps/dozzle
```

### 本地缓存与宿主机路径

部分应用默认使用相对路径（`./data`、`./pic` 等），数据会落在 1Panel 应用安装目录下，
便于备份迁移。如需绑定特定宿主机目录，安装后在 compose 里调整。

### 我做的修正

这些包在制作时对原始 docker-compose 做了必要修正，主要包括：

- **端口错配**：Cloudreve 网页端口是 5212（不是 6888，6888 是 aria2）；ruTorrent 的
  5000 是 scgi 内部端口，已移除对外映射
- **数据目录错配**：Pixhelf 数据目录已从 `.pixhelf-cache` 改为 `.pixhelf-data`
  （旧名会导致启动即崩）；Cloudreve 数据目录是 `/cloudreve/data`
- **只读挂载**：Pixhelf 相册目录需读写（支持上传），原 `:ro` 已去掉
- **镜像版本**：多处 `latest` 已钉到具体版本（部分项目 `latest` 与正式版 digest 不同）
- **存储卷**：kvrocks 类应用必须用命名卷（配置文件在数据目录内，bind mount 会遮掉
  导致启动失败）

具体每个应用的注意事项见其目录下 `README.md`。

## 安全提示

- 含 Netflix 类影视聚合应用（MoonTV/DecoTV 等），**仅供个人学习使用，请勿公开分享实例**。
- 部分应用挂载 `docker.sock`（如 Dozzle），等于宿主机 root 级权限，**切勿公网裸奔**。
- 请自行替换所有默认密码，并遵守所在地法律与各项目许可协议。

## 许可

各应用包的元数据与编排由本仓库整理；应用本身版权归各上游项目所有，请遵守各自的
开源协议（如 LunaTV 为 CC BY-NC-SA，Cloudreve 为 GPL，其余多为 MIT）。

## 自动更新（每周一 05:30，cnb 定时工作流）

仓库使用 cnb 云原生构建的定时任务
[`.cnb.yml`](.cnb.yml)：每周一 **05:30（Asia/Shanghai）** 自动检测上游镜像的
新版本并生成新的版本目录；另在「云原生构建」页面提供 `web_trigger_update`
手动触发入口，随时可跑一次。

**流程**

1. `scripts/check_updates.py` 读取每个应用最新版本目录里的镜像地址，向对应 registry
   （Docker Hub、`ghcr.io` 或其他 OCI registry）拉取**全部 tag**（跟随分页，遇到
   429/5xx 会退避重试），按语义化版本找出比当前更新的正式版。预发布（`-rc`、
   `-beta`、`-test-build` 等）不会被自动采纳；浮动 tag（`latest`、`beta`）和
   digest 固定的镜像会被标记为不可比较并跳过。**跨大版本**（例如 `v3.x` → `v4.0`）
   默认只报告、不生成：新大版本经常改动环境变量 / 卷 / 服务名，套用旧编排会装坏，
   确认差异后可手动打开 `allow_major`。私有自建应用（`cloudreve-new`）通过
   `--exclude` 排除，不参与检测。
2. `scripts/collect_candidates.py` 把候选整理成 `candidates.json`；无候选时直接结束，
   不产生提交。
3. `scripts/apply_updates.py --keep 3` **复制**当前版本目录为新版本目录，并把里面的
   镜像 tag 改到新版本——同一仓库的镜像会一起改（包括注释里的国内镜像兜底行
   `ghcr.nju.edu.cn/...` 和多 registry 的同一镜像），`redis`、`kvrocks` 这类依赖
   镜像保持不动。随后执行**滑动窗口裁剪**：每个应用最多保留 **3 个编号版本目录**，
   超出时删除最旧的（按语义版本排序，`0.10.0` 正确排在 `0.9.0` 之后）。`latest` /
   `beta` 浮动目录与 `sha-xxxx` digest 目录**不计入窗口、永不删除**。
4. `scripts/validate_changed.py` 用 `validate_app_package.py` 校验本次改动过的应用，
   结构不合规就整批中止，坏包不会进仓库。
5. 全部通过后用流水线内置 `CNB_TOKEN` 自动 `git commit` + `git push` 回 main，
   提交信息由 `scripts/summarize.py` 生成；push 前先 `pull --rebase` 避免冲突。

**1Panel 会自动把每个版本目录识别为一个可选版本**（官方 mysql 就有 4 个版本目录），
应用级 `data.yml` 中 `crossVersionUpdate: false` 表示不跨版本升级，用户可自行选择版本。

### 手动触发

仓库「云原生构建」页面选择 `web_trigger_update` 即可立即跑一次完整流程；
定时任务列表里的「触发」按钮也可手动执行每周任务。

### 版本目录与历史版本

每个应用下的每个子目录都是一个**可在 1Panel 中选择安装的版本**。当前共 **68 个
版本目录**（26 个应用）。

历史版本按以下规则补齐：

| 情况 | 处理 |
|---|---|
| 上游有同大版本的版本化 tag（GHCR） | 已补齐，如 3x-ui、fluxdown |
| 上游跨大版本（编排结构已变） | **不补**。例如 3x-ui 1.x 与 3.x 的 compose 结构完全不同，套用会把包装坏 |
| 上游只有 `latest` 且无版本 tag | 改用 **digest 固定**（`pansou`、`tyopen`），见下 |
| 上游官方就用浮动 tag（`litepan` 的 `beta`） | 保持原样，官方推荐即如此 |

#### digest 固定说明

`pansou`、`tyopen` 上游从不发布版本化 tag（pansou 有 105 个 `sha-xxx` 但 `latest` 不对应任何一个；
tyopen 只有 1 个 `latest`）。这两个应用改为按 **digest** 固定：

```yaml
image: ghcr.io/fish2018/pansou-web@sha256:36b1378...
```

**代价**：digest 没有语义版本号，自动更新脚本无法检测新版本，这两个应用会停在当前版本。
升级需手动改 digest：

```bash
# 取最新 digest
curl -sI -H "Authorization: Bearer $(curl -s "https://ghcr.io/token?scope=repository:fish2018/pansou-web:pull&service=ghcr.io" | jq -r .token)" \
  -H "Accept: application/vnd.oci.image.index.v1+json" \
  https://ghcr.io/v2/fish2018/pansou-web/manifests/latest | grep -i docker-content-digest
```

自动更新脚本会把这两个应用标为 `pinned` 并跳过，不会误报。

### 已知限制

- **浮动 tag 应用不会自动更新**：`fastnet`、`pansou`、`tyopen`（`latest`）、
  `litepan`（`beta`）。它们的镜像没有版本号可比较，需要改为具体版本 tag 后才能纳入。
- **`cloudreve-new` 是自建镜像**：`ghcr.io/sfr97/cloudreve-new`（源码 sfr97/Cloudreve-New），
  上游同时发布 `4.x` 与 `v4.x` 两种 tag，自动更新只跟随版本号最大的那个。
- **冒烟测试会拉取真实镜像**：单个应用几十到几百 MB，全部更新时耗时较长，因此默认关闭，
  只在手动触发时用 `smoke` 打开。