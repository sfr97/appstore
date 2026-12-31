#!/bin/bash
# freebie-radar init hook.
#
# Generated from official installation evidence:
#   - https://github.com/ZiChuanLan/freebie-radar/blob/main/docker-compose.yml
#     mounts `./data:/data`, so the host directory must exist before `up`.
#   - https://github.com/ZiChuanLan/freebie-radar/blob/main/Dockerfile
#     creates /data in the image and declares VOLUME ["/data"]; the SQLite
#     database lands at /data/radar.db (DATABASE_PATH).
#
# Runs with the install directory as cwd, before the container starts.
set -euo pipefail

mkdir -p data
chmod 755 data 2>/dev/null || true

echo "init: data directory ready"