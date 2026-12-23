## 产品介绍

**Dozzle** 是一个轻量的、网页式的 Docker 日志实时查看器。它把容器的实时日志直接推到浏览器，不落盘、不建索引，占用极小。适合快速排查某个容器为什么起不来，或同时盯多个服务的日志。

## 主要功能

- **实时日志**：在浏览器中实时串流容器 stdout/stderr，不存储日志文件
- **多种搜索**：容器名模糊搜索，日志内支持正则搜索和 SQL 查询
- **分屏查看**：可同时并排查看多个容器的日志
- **实时统计**：显示容器 CPU 与内存实时占用
- **多主机**：可连接远程 agent 监控其他 Docker 主机
- **轻量**：镜像约 7MB，内存占用极小

## 使用说明

安装完成后访问：

```
http://<服务器IP>:<网页端口>/
```

左侧列出所有容器，点进去即可看到实时日志。

### 端口

| 端口 | 用途 |
|---|---|
| 8080（容器内） | Web UI，本包映射（宿主端口可改，你原来的 55080 可直接填） |

## ⚠️ 安全（非常重要）

**Dozzle 挂载了 `/var/run/docker.sock`**。Docker socket 在宿主机上**等同于 root 权限**——能访问它的人可以读取**所有容器**的日志、查看环境变量等敏感信息。

所以：

- **绝不要把这个端口裸奔到公网**。默认部署无任何登录。
- 只在**内网 / localhost / VPN** 使用，或放在**带鉴权的反向代理**之后。
- 如果一定要对外，请开启内置登录（见下）并配合 HTTPS。

### 可选功能（默认全关）

Dozzle 支持容器操作、容器终端、登录等，都通过环境变量开启，默认关闭。开启会进一步扩大攻击面，请谨慎：

```yaml
environment:
  DOZZLE_ENABLE_ACTIONS: "true"    # 允许 启动/停止/重启 容器
  DOZZLE_ENABLE_SHELL: "true"      # 允许进入容器终端
  DOZZLE_AUTH_PROVIDER: "simple"   # 开启内置登录（账号库在 /data）
```

需要的话把这些加到 compose 的 `environment` 里。**开启 SHELL/ACTIONS 后更要严格限制访问来源。**

### 关于 /data

`/data` 存 Dozzle 自己的用户数据库（用于 simple 登录）。本包挂到 `./data`，账号可持久化。不开登录时它也无害。

## 关闭统计

本包已设置 `DOZZLE_NO_ANALYTICS=true`——否则 Dozzle 会向 Google Analytics 发送匿名使用统计。

## 版本

镜像走自建转存 `ghcr.io/sfr97/dh-dozzle`（国内可换 `ghcr.nju.edu.cn/sfr97/dh-dozzle`，与上游 `amir20/dozzle` 同 digest）。多架构：amd64 / arm64 / arm/v6 / arm/v7。

> 注意：Dozzle 官方 README 里举例的版本号是旧版，实际最新是 v11.5.0，以本包为准。

## 许可

MIT License。
