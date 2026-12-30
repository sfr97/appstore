#!/bin/bash
# Uninstall hook: repair a missing .env so image cleanup can proceed.
set -uo pipefail

if [ -s .env ]; then
    echo "uninstall: .env present, leaving it untouched"
    exit 0
fi

echo "uninstall: .env missing, writing placeholder so image removal can proceed"

cat > .env <<'ENVEOF'
CONTAINER_NAME=whois
PANEL_APP_PORT_HTTP=8043
TZ=Asia/Shanghai
WHOIS_LOG_LEVEL=info
WHOIS_RATE_LIMIT=60
WHOIS_REDIS_ADDR=
WHOIS_AUTH_KEYS=
WHOIS_BOOTSTRAP_INTERVAL=86400
WHOIS_BATCH_ENABLED=false
ENVEOF

echo "uninstall: wrote placeholder .env (keys only, previous values unavailable)"
