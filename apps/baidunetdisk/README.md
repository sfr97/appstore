## 产品介绍

**百度网盘（网页版）** 把百度网盘官方客户端放进容器里跑，用浏览器访问容器内置的 VNC 桌面，就能像在 Windows 上一样操作网盘：登录、上传、下载、分享、离线任务都在这个桌面里完成。镜像来自 `gshang2017/docker` 项目，实际发布在 Docker Hub 的 `johngong/baidunetdisk`。

`latest` 是多架构镜像：

| 宿主机架构 | 镜像里的网盘版本 |
|---|---|
| amd64 | 8.11.2 |
| arm64 | 4.17.7 |

## 镜像地址

默认拉 `johngong/baidunetdisk:latest`（Docker Hub）。`extra-mirrors.txt` 里已登记这条镜像，等 `docker-mirror` 转存到 ghcr 后，把 compose 里的 image 行换成（南大加速在国内更快）：

```yaml
image: ghcr.nju.edu.cn/sfr97/dh-baidunetdisk:latest
```

转存机制慢或要立刻能拉，也可以先保留 Docker Hub 原地址，前提是服务器配了镜像加速。

## 主要功能

- **浏览器操作**：不用装客户端，打开 `http://服务器IP:5800` 就是网盘界面
- **下载落本地**：下载的文件直接存到宿主机目录，方便别的服务接着处理
- **账号隔离**：每个容器登录一个账号，多账号就多开几个
- **可选 VNC**：5900 端口留给 VNC 客户端，需要更顺滑的操作时用

## 使用说明

安装完成后访问：

```
http://<服务器IP>:<网页端口>
```

进去之后如果提示输入密码，就是安装时填的 VNC 密码（留空则不校验）。

**确认下载目录**：进网盘后点右上角「设置」→ 传输，看下载位置是不是 `/config/baidunetdiskdownload`；不是的话改过来，这样文件才会落到宿主机的 `downloads` 目录。留在容器内部的话，容器重建就没了。

两个目录（在面板的应用安装目录下，默认 `/opt/1panel/apps/baidunetdisk/baidunetdisk/latest/`）：

| 目录 | 用途 |
|---|---|
| `config` | 配置与登录状态，**不能删** |
| `downloads` | 下载的文件落这里 |

## 注意事项

- **共享内存必须够**：compose 里已设 `shm_size: 256mb`。删掉或调小会出现白屏、`render-process-gone` 崩溃。
- **文件夹权限**：容器以 `USER_ID`/`GROUP_ID`（默认 1000）运行，宿主机 `config`、`downloads` 目录属主不一致就会写不进去，可以改成 `chown -R 1000:1000` 或者把这两个值改成目录的实际属主。
- **登录异常**：如果重启后登录卡住，删掉 `config/baidunetdiskdata.db`（下载进度会保留）；网盘设置闪退就删 `config/userConf.db`，然后重启容器。
- 出现 `ERROR MEMORY sqlcipher_mlock` 时，在 compose 里加一段 `ulimits:` → `memlock: -1`（软硬限制都写 -1）再重建容器。
- 这是社区镜像，不是百度官方发布；账号与会员权益跟官方客户端一致。
