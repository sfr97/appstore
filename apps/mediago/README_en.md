## Introduction

**MediaGo** is a video downloader that runs headless in a container and is driven from a browser dashboard: paste a link, or let it sniff the video URLs on a page. Under the hood it uses yt-dlp for the thousand-plus supported sites and N_m3u8DL-RE for streaming segments, and it can transcode a finished download without leaving the panel.

The desktop build adds browser-extension sniffing; the container build exposes the same HTTP API and web panel on a server.

## Features

- Download from any site yt-dlp supports (YouTube, Bilibili, X, Instagram, Reddit, ...)
- m3u8 / live-stream segment downloads
- Task list with progress, pause and retry in the web UI
- Format and quality conversion after download
- HTTP API for scripts and other tools

## Usage

Open `http://<server-ip>:<web-port>` after installation.

**The first visit asks for an initialization code.** The most reliable way is reading the file on the host (the image is minimal, so `docker exec ... cat` may not have `cat` available):

```
cat /opt/1panel/apps/mediago/mediago/3.6.0/mediago/data/setup-token
```

That path is only the default convention; use the install directory shown in the panel for this app, then look for `mediago/data/`. You can also try the command from the upstream docs:

```
docker exec mediago cat /app/mediago/data/setup-token
```

Use whichever works. The file is deleted once setup succeeds.

## Notes

- The container listens on 8899 and that port is fixed; only the host mapping is configurable.
- A single `./mediago` volume holds config, the setup token and downloads. Do not delete it.
- The image is Distroless with no shell or package manager; troubleshoot through `docker logs` and the panel API.
