# PostgreSQL

开源关系型数据库。镜像为 Docker 官方 `postgres` 的 `-alpine` 变体，经 `ghcr.nju.edu.cn/sfr97/dh-postgres` 南京大学镜像加速。

## 版本

| 目录 | 上游 | 说明 |
|------|------|------|
| `19.0-alpine` | `postgres:19.0-alpine` | 最新大版本 |
| `18.7-alpine` | `postgres:18.7-alpine` | 18 系最新补丁 |
| `18.6-alpine` | `postgres:18.6-alpine` | 18 系上一补丁 |

应用目录跟随 Docker 上游 tag 自动更新，只保留同后缀族（`-alpine`）的最新版本，不会被 `-bookworm`、`-trixie` 等变体顶掉。

## 安装

1. 在应用商店搜索「PostgreSQL」，选择版本安装。
2. 表单只有三项：用户名（默认 `user`，随机生成）、密码（随机生成）、端口（默认 5432）。

装完后默认数据库 `postgres` 已存在，用表单里的用户名 / 密码连接即可：

```bash
psql -h <服务器IP> -p 5432 -U <用户名> -d postgres
```

## 数据目录

数据持久化在应用目录的 `./data`，容器内挂载点为 `/var/lib/postgresql`。

PostgreSQL 18 起官方镜像把 `PGDATA` 从 `/var/lib/postgresql/data` 改成 `/var/lib/postgresql/<大版本>/docker`，所以挂载点统一取上一级 `/var/lib/postgresql`，18 与 19 都能正确持久化。**不要**改成 `/var/lib/postgresql/data`，否则 18 以上会写到容器层，重建容器数据就丢了。

## 升级注意

- 同一大版本内换补丁版（18.6 → 18.7）只要换镜像重启即可，数据兼容。
- 跨大版本（18 → 19）**不能**直接起新容器，必须 `pg_upgrade` 或逻辑备份后导入。安装新版本前先备份 `./data`。
