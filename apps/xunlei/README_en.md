## Introduction

**Xunlei Remote Download** packages the Xunlei NAS (Synology) suite into a container (unofficial project `cnk3x/xunlei`). After signing in with your Xunlei account in the browser you can add download tasks remotely: magnet links, BitTorrent, direct HTTP links and Xunlei cloud retrieval are all supported, with tasks and progress visible on the web UI.

Two versions are available:

- `4.0.0-beta` - upstream's rebuilt version, small image (~5 MB), the suite is downloaded on demand; marked beta upstream
- `3.20.2` - the 3.x stable branch

## Features

- Web UI to add, pause and remove tasks with live speed and progress
- Offline download: magnet / BT / HTTP links are fetched by Xunlei servers and pulled back locally
- Cloud retrieval: files in your Xunlei cloud drive can be pulled to this server
- Adjustable identity via `XL_UID` / `XL_GID` so downloaded files are owned by the account you choose

## Usage

Open `http://<server-ip>:<port>` after installation and sign in with your Xunlei account.

Directories (under the panel app directory, default `/opt/1panel/apps/xunlei/xunlei/<version>/`):

| Directory | Purpose |
|---|---|
| `data` | Login state, tasks and progress - do not delete |
| `downloads` | Downloaded files |
| `cache` | Suite cache, re-downloaded from Xunlei servers if removed |

To store downloads elsewhere, change the host side of `./downloads:/xunlei/downloads` in the compose file and recreate the container.

## Notes

- Keep `cap_add: [SYS_ADMIN]`; the suite installer needs it and the container will not start without it (upstream uses the same, alternatively `privileged` 模式).
- The first start needs outbound internet access: the suite is downloaded from `down.sandai.net`.
- The container port is fixed at `2345`; the published host port is chosen at install time (default 2345).
- This is a third-party containerized build of the official Xunlei NAS suite, not an official Xunlei image.
