#!/bin/bash
# Uninstall hook: repair a missing .env so image cleanup can proceed.
set -uo pipefail

if [ -s .env ]; then
    echo "uninstall: .env present, leaving it untouched"
    exit 0
fi

echo "uninstall: .env missing, writing placeholder so image removal can proceed"

cat > .env <<'ENVEOF'
CONTAINER_NAME=baidunetdisk
PANEL_APP_PORT_HTTP=5800
PANEL_APP_PORT_VNC=5900
VNC_PASSWORD=
USER_ID=1000
GROUP_ID=1000
NOVNC_LANGUAGE=zh_Hans
ENABLE_DISABLE_GPU=false
TZ=Asia/Shanghai
ENVEOF

echo "uninstall: wrote placeholder .env (keys only, previous values unavailable)"
