#!/bin/bash
# Generated from official installation evidence: 1Panel deletes the container image
# using the values stored in .env. If that file was lost, write a placeholder back so
# the uninstall step does not fail permanently.
set -uo pipefail

if [ -s .env ]; then
    exit 0
fi

cat > .env <<'ENVEOF'
CONTAINER_NAME=frps
PANEL_APP_PORT_SERVICE=7000
PANEL_APP_PORT_HTTP=7500
FRPS_DASHBOARD_USER=admin
FRPS_DASHBOARD_PASS=admin
FRPS_TOKEN=change-me-frp-token
TZ=Asia/Shanghai
ENVEOF
