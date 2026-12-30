#!/bin/bash
# Uninstall hook: repair a missing .env so image cleanup can proceed.
set -uo pipefail

if [ -s .env ]; then
    echo "uninstall: .env present, leaving it untouched"
    exit 0
fi

echo "uninstall: .env missing, writing placeholder so image removal can proceed"

cat > .env <<'ENVEOF'
CONTAINER_NAME=nginxpulse
PANEL_APP_PORT_HTTP=8088
PANEL_APP_PORT_API=8089
PUID=1000
PGID=1000
TZ=Asia/Shanghai
ENVEOF

echo "uninstall: wrote placeholder .env (keys only, previous values unavailable)"
