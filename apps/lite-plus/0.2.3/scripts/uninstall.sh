#!/bin/bash
# Uninstall hook: repair a missing .env so image cleanup can proceed.
#
# 1Panel's deleteAppInstall() runs, in order:
#   1. compose.Down()          -- tolerates missing ${VAR}
#   2. runScript(..., "uninstall")  -- THIS script
#   3. GetContent(.env)        -- errors when .env is absent, with no fallback
# Because step 2 runs before step 3, recreating .env here unblocks "delete image".
# Only absent keys are filled; any surviving value is preserved.
set -uo pipefail

if [ -s .env ]; then
    echo "uninstall: .env present, leaving it untouched"
    exit 0
fi

echo "uninstall: .env missing, writing placeholder so image removal can proceed"

cat > .env <<'ENVEOF'
CONTAINER_NAME=lite-plus
PANEL_APP_PORT_HTTP=28777
PANEL_APP_PORT_HTTPS=37888
TZ=Asia/Shanghai
ENVEOF

echo "uninstall: wrote placeholder .env (keys only, previous values unavailable)"
