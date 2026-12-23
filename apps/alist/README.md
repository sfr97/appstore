## 默认账户密码

容器列表点击 `终端` 按钮，进入容器内执行命令设置密码。

- **生成随机密码**：`./alist admin random`
- **手动设置密码**：`./alist admin set NEW_PASSWORD`

## 产品介绍

**AList** 是一个支持多种存储，支持网页浏览和 WebDAV 的文件列表程序，由 gin 和 Solidjs 驱动。

## 支持的存储

- 本地存储
- [阿里云盘](https://www.aliyundrive.com/)
- OneDrive / Sharepoint（[国际版](https://www.office.com/), [世纪互联](https://portal.partner.microsoftonline.cn),de,us）
- [天翼云盘](https://cloud.189.cn) (个人云, 家庭云)
- [GoogleDrive](https://drive.google.com/)
- [123云盘](https://www.123pan.com/)
- FTP / SFTP
- [PikPak](https://www.mypikpak.com/)
- [S3](https://aws.amazon.com/cn/s3/)
- [Seafile](https://seafile.com/)
- [又拍云对象存储](https://www.upyun.com/products/file-storage)
- WebDav(支持无API的OneDrive/SharePoint)
- Teambition（[中国](https://www.teambition.com/ )，[国际](https://us.teambition.com/ )）
- [分秒帧](https://www.mediatrack.cn/)
- [和彩云](https://yun.139.com/) (个人云, 家庭云)
- [Yandex.Disk](https://disk.yandex.com/)
- [百度网盘](http://pan.baidu.com/)
- [UC网盘](https://drive.uc.cn)
- [夸克网盘](https://pan.quark.cn)
- [迅雷网盘](https://pan.xunlei.com)
- [蓝奏云](https://www.lanzou.com/)
- [阿里云盘分享](https://www.aliyundrive.com/)
- [谷歌相册](https://photos.google.com/)
- [Mega.nz](https://mega.nz)
- [一刻相册](https://photo.baidu.com/)
- SMB
- [115](https://115.com/)
- Cloudreve
- [Dropbox](https://www.dropbox.com/)

## 镜像来源

`docker-compose.yml` 与 1Panel 官方应用商店（[1Panel-dev/appstore](https://github.com/1Panel-dev/appstore)）一致，
只把 image 换成本仓库转存的 `ghcr.io/sfr97/dh-alist`，国内走南京大学代理 `ghcr.nju.edu.cn` 拉取。
原镜像在 CNB 制品库（`docker.cnb.cool`）是私有的，1Panel 匿名拉取会 401 失败，这里改走 public 的 ghcr。
