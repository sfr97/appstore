#!/bin/bash
# Generated from official installation evidence: 1Panel deletes the container image
# using the values stored in .env. If that file was lost, write a placeholder back so
# the uninstall step does not fail permanently.
set -uo pipefail

if [ -s .env ]; then
    exit 0
fi

cat > .env <<'ENVEOF'
CONTAINER_NAME=frpc
FRPC_SERVER_ADDR=127.0.0.1
FRPC_SERVER_PORT=7000
FRPC_TOKEN=change-me-frp-token
TZ=Asia/Shanghai
ENVEOF
