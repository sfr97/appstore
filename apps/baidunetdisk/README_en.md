## Introduction

**Baidu Netdisk (web edition)** runs the official Baidu Netdisk client inside a container and exposes it through a built-in VNC desktop, so you can sign in, upload, download, share and manage cloud files from the browser. The image comes from the `gshang2017/docker` project and is published on Docker Hub as `johngong/baidunetdisk`.

`latest` is multi-arch: amd64 ships Baidu Netdisk 8.11.2, arm64 ships 4.17.7.

## Image source

The compose file pulls `johngong/baidunetdisk:latest` from Docker Hub. Once the image is mirrored to ghcr by `docker-mirror`, switch the image line to `ghcr.nju.edu.cn/sfr97/dh-baidunetdisk:latest` for faster pulls in mainland China.

## Features

- Operate the client from any browser at `http://<server-ip>:5800`
- Downloads land directly in a host folder that other services can pick up
- One account per container; run several containers for several accounts
- Optional VNC access on port 5900 for a smoother desktop

## Usage

Open `http://<server-ip>:<web-port>` after installation. If prompted, use the VNC password you set at install time (empty means no password).

**Check the download folder**: in the client, open Settings -> Transfer and make sure the download location is `/config/baidunetdiskdownload` (the mounted host `downloads` folder). If it points inside the container, files are lost when the container is recreated.

Directories (under the panel app directory, default `/opt/1panel/apps/baidunetdisk/baidunetdisk/latest/`):

| Directory | Purpose |
|---|---|
| `config` | Configuration and login state - do not delete |
| `downloads` | Downloaded files |

## Notes

- Keep `shm_size: "256mb"`; a smaller value causes a white screen or `render-process-gone` crashes.
- The container runs as `USER_ID`/`GROUP_ID` (default 1000); host folders owned by another user must be chowned or the IDs changed.
- If login hangs after a restart, delete `config/baidunetdiskdata.db` (download progress is kept); if the settings window crashes, delete `config/userConf.db` and restart.
- On `ERROR MEMORY sqlcipher_mlock`, add `ulimits:` with `memlock: -1` to the compose file and recreate.
- Community image, not an official Baidu release.
