#!/bin/bash
# Uninstall hook: repair a missing .env so image cleanup can proceed.
set -uo pipefail

if [ -s .env ]; then
    echo "uninstall: .env present, leaving it untouched"
    exit 0
fi

echo "uninstall: .env missing, writing placeholder so image removal can proceed"

cat > .env <<'ENVEOF'
CONTAINER_NAME=iptv-api
PANEL_APP_PORT_HTTP=8080
PUBLIC_URL=
PUBLIC_DOMAIN=127.0.0.1
PUBLIC_SCHEME=http
TZ=Asia/Shanghai
ENVEOF

echo "uninstall: wrote placeholder .env (keys only, previous values unavailable)"
