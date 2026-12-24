# MongoDB

开源文档数据库。镜像为 Docker 官方 `mongo`，经 `ghcr.nju.edu.cn/sfr97/dh-mongodb` 南京大学镜像加速。

## 版本

| 目录 | 上游 | 说明 |
|------|------|------|
| `8.3.18` | `mongo:8.3.18` | 最新线 |
| `8.0.4` | `mongo:8.0.4` | 8.0 长期线 |
| `7.0.50` | `mongo:7.0.50` | 7 系最新补丁 |

版本目录跟随 Docker 上游 tag 自动更新。

## 安装

表单三项：root 用户名（默认 `mongo`，随机生成）、root 密码（随机生成）、端口（默认 27017）。

装完用 root 账号连接，首次连接会自动建好 `admin` 库的管理员：

```bash
mongosh "mongodb://<用户名>:<密码>@<服务器IP>:27017/?authSource=admin"
```

或连接串给应用用：

```
mongodb://<用户名>:<密码>@<服务器IP>:27017/?authSource=admin
```

注意 `authSource=admin` 不能漏，root 账号建在 `admin` 库里，指错库会认证失败。

## 数据目录

数据持久化在应用目录的 `./data`，容器内挂载点为 `/data/db`。

## 升级注意

- 同一大版本内换补丁版（8.0.3 → 8.0.4）换镜像重启即可。
- 跨大版本（7 → 8）必须先 `mongodump` 备份，升级后用 `mongorestore` 导入；MongoDB 不支持跨大版本直接启动旧数据目录。
