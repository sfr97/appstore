#!/bin/bash
# home-assistant uninstall hook.
#
# 1Panel's deleteAppInstall() runs, inside its `uninstall` closure and in this
# order:
#   1. compose.Down(GetComposePath())
#   2. runScript(t, install, "uninstall")  -- THIS script
#   3. if (DeleteImage) GetContent(GetEnvPath())
# Step 3 errors out when .env is gone and has no ForceDelete fallback, so
# uninstalling with "delete image" checked fails forever once .env is lost.
# Because step 2 runs before step 3, recreating .env here unblocks it.
#
# Only absent keys are written; anything still in .env is preserved.
set -uo pipefail

if [ -s .env ]; then
    echo "uninstall: .env present, leaving it untouched"
    exit 0
fi

echo "uninstall: .env missing, writing placeholder so image removal can proceed"

cat > .env <<'ENVEOF'
CONTAINER_NAME=home-assistant
PANEL_APP_PORT_HTTP=8123
TZ=Asia/Shanghai
ENVEOF

echo "uninstall: wrote placeholder .env (keys only, previous values unavailable)"
