# Home Assistant

开源本地智能家居中枢，单容器运行，数据全部存在自己的服务器上。

## 产品介绍

Home Assistant 把家里散落的设备统一到一个网页里：小米、涂鸦、HomeKit、MQTT、Modbus、ESPHome、Zigbee2MQTT、路由器、NAS、电视盒子，官方集成列表有上千项。打开浏览器就能看到每个设备的状态、开关灯、调温度，也能把「晚上十点如果客厅还有人就把灯调暗」这类规则写成自动化，按时间、传感器数值、手机是否在家来触发。

它跑在你自己的机器上：账号、设备历史、录制数据都写在本地 `/config` 里，不经过厂商云，断网也能控制（局域网内）。仪表盘可以自己拖拽排版，手机 App 和网页共用同一套界面。首次打开会出现引导页，创建管理员账号、填一下家庭位置和时区就能用。

- 统一接入：Zigbee / Z-Wave / Wi-Fi / 蓝牙（需额外配置）/ MQTT / HTTP 设备
- 自动化与脚本：按时间、状态、模板条件触发，支持场景与蓝图
- 历史与统计：内置 SQLite 记录器，可换 MariaDB / InfluxDB
- 本地优先：默认不依赖外部云，可自行开启远程访问

## 部署说明

单容器，镜像 `homeassistant/home-assistant`（amd64 / arm64），容器内监听 `8123`，安装时选一个宿主机端口和时区即可。首次启动要拉取依赖并初始化数据库，页面大约 30–90 秒后才可用。

配置和数据都在挂载的 `./data`（容器内 `/config`）里，**升级、重建容器前备份这个目录就等于备份了整个系统**，其中包括 `configuration.yaml`、`.storage/`、`home-assistant_v2.db`。安装目录下的 `data` 就是它。

### 关于设备自动发现

默认用 1Panel 的 `1panel-network` 桥接网络，只能通过 IP 手动添加设备。想让 Home Assistant 自动发现局域网设备（mDNS、SSDP、DHCP 探测，比如让它自己找出同网段的小米网关、Chromecast、打印机），需要把它切到 host 网络：安装后在「已安装 → 参数」里删掉端口映射与网络段，加一行 `network_mode: host`，再重建容器，访问地址改为 `http://服务器IP:8123`。

### 版本

上游每天出 `dev`、每周出 `beta`/`rc`、每月出正式版，这里钉的是正式版 `2026.12.4`，重建容器不会被动升级。要跟最新版，把 compose 里的镜像标签改成 `stable` 或换成新版本目录。

## 相关链接

- 官网：<https://www.home-assistant.io>
- 安装文档：<https://www.home-assistant.io/installation/>
- 源码：<https://github.com/home-assistant/core>
