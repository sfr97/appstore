## 使用说明

- 支持的数据库版本: 
    - V2 版本：MySQL ≥ 5.7，PostgreSQL ≥ 12.14
    - V3 版本及以上：不再支持 MySQL，仅支持 PostgreSQL
- 首次登录默认用户名: `admin`
- 默认密码: `umami`

## 产品介绍

**Umami** 是 Google Analytics 的简单、快速、注重隐私的替代方案。

## 主要功能

- **实时数据监控**：提供实时网站访问数据，包括访客数量、页面浏览量等。
- **流量来源追踪**：分析和显示网站访问流量的来源，包括搜索引擎、推荐网站等。
- **地理位置分析**：展示访客的地理位置分布情况，帮助了解用户所在地区分布。
- **关键指标跟踪**：提供关键指标如会话时长、页面停留时间等，帮助优化用户体验和网站内容。

## 镜像来源

`docker-compose.yml` 与 1Panel 官方应用商店（[1Panel-dev/appstore](https://github.com/1Panel-dev/appstore)）一致，
只把 image 换成本仓库转存的 `ghcr.io/sfr97/dh-umami`，国内走南京大学代理 `ghcr.nju.edu.cn` 拉取。
原镜像在 CNB 制品库（`docker.cnb.cool`）是私有的，1Panel 匿名拉取会 401 失败，这里改走 public 的 ghcr。
