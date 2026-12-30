#!/bin/bash
# Uninstall hook: repair a missing .env so image cleanup can proceed.
#
# 1Panel deleteAppInstall() order: compose.Down -> runScript(uninstall) ->
# GetContent(.env) when "delete image" is checked. The last step errors when
# .env is gone and has no force-delete fallback, so recreate a placeholder here.
set -uo pipefail

if [ -s .env ]; then
    echo "uninstall: .env present, leaving it untouched"
    exit 0
fi

echo "uninstall: .env missing, writing placeholder so image removal can proceed"

cat > .env <<'ENVEOF'
CONTAINER_NAME=xunlei
PANEL_APP_PORT_HTTP=2345
XL_UID=0
XL_GID=0
TZ=Asia/Shanghai
ENVEOF

echo "uninstall: wrote placeholder .env (keys only, previous values unavailable)"
