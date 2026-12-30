## Introduction

**IPTV API** maintains IPTV streams for you: it collects endpoints from subscription sources and channel templates, speed-tests, deduplicates and filters them, then publishes ready-to-use m3u / txt playlists together with a results page. Running in a container it can refresh on an interval or schedule.

## Features

- Scheduled or interval-based refresh inside the container
- Speed testing and filtering by latency, resolution and throughput
- m3u, txt and TVBox outputs written to the `output` folder
- Web page for results and playback at `http://IP:port/`
- Channel templates in `config` control order and grouping

## Usage

Open `http://<server-ip>:<web-port>`.

**Generated playlists embed the access URL**, so set the full public URL in the panel (for example `http://1.2.3.4:8080`). Leaving it empty falls back to `PUBLIC_DOMAIN` plus the port.

Outputs under `output`:

| Path | Content |
|---|---|
| `result.m3u` / `result.txt` | Main result, usable in PotPlayer, VLC and TV boxes |
| `ipv4/` `ipv6/` | Results split by protocol |
| `epg/` | EPG data |
| `hls.m3u` / `hls.txt` | Only when RTMP relay is enabled |
| `log/` | Run, speed-test, statistics and unmatched-channel logs |

The web service also serves the playlists directly:

```
http://<server-ip>:<port>/m3u
http://<server-ip>:<port>/txt
http://<server-ip>:<port>/ipv4/m3u
http://<server-ip>:<port>/ipv6/m3u
```

`/log/result`, `/log/speed-test`, `/log/statistic` and `/log/unmatch` expose logs; append `?format=jsonl` for structured output.

`config/config.ini` holds the update interval, speed-test options and sources; restart the container after editing.

## Notes

- Container port 8080 is fixed; only the host mapping changes - keep the public URL in sync.
- The first start takes a few minutes for collection and speed testing.
- Sources are yours to configure; mind copyright and local rules.
- Licensed AGPL-3.0.
