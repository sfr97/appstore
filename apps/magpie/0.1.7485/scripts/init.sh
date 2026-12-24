#!/bin/bash
# magpie init hook.
#
# Generated from official installation evidence:
#   - https://usemagpie.ai/docs/docker: "User | nonroot (uid 65532)" and
#     "A folder bind-mounted at /config works in place of the named volume,
#     if uid 65532 can write it: sudo chown -R 65532:65532 <dir>". The image
#     therefore runs unprivileged and will not create or claim /config itself;
#     a root-owned ./data mounted there makes every write fail with EACCES
#     (providers, keys and usage all live under /config).
#   - 1Panel copies the package directory as root and runs this hook from the
#     install directory before `docker compose up`, which is the only moment a
#     chown can be applied without the user touching the host by hand.
#
# Only ownership and existence are handled here; there is no state to migrate.
set -euo pipefail

mkdir -p data

# chown needs root (the hook runs as root); if it is unavailable, 0777 is
# enough for uid 65532 to write, which is all magpie needs.
if ! chown -R 65532:65532 data 2>/dev/null; then
    chmod -R 0777 data
fi

echo "init: data directory ready for uid 65532"
