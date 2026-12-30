## Introduction

**Cloudbak** backs up WeChat chat history to your own server. Sign in through the web UI and browse messages by contact and date; text, images, voice and video stay on your disk instead of a third-party cloud.

> **Upstream status**: the GitHub repository has been retired and its source and prebuilt packages removed - only a takedown notice remains. This app package is built from the `likeflyme/cloudbak:2.4.0` image still published on Docker Hub (2026-04-30) plus the official site docs. It works, but there will be **no more features or security fixes**, and the image can disappear at any time.

## Features

- Self-hosted storage under the host `data` folder
- Browse history by contact, date and keyword in the browser
- Multiple accounts per instance
- Images, voice messages and videos included

## Usage

Open `http://<server-ip>:<web-port>`. The first visit redirects to a setup page where you create the admin account.

Follow https://www.cloudbak.org for the WeChat-side export steps.

## Notes

- Never delete `./data` (mounted at `/app/data`); accounts, indexes and backups live there.
- Container port 9527 is fixed; only the host mapping changes.
- Unmaintained project handling WeChat data - judge compliance and risk yourself.
- Keep it off the public internet or put authentication in front of it.
