#!/usr/bin/env bash
# Open a private game with the installed Studio mount. Pass --save /path/to/party.oysav to bring a party.
set -euo pipefail
repo=$(realpath "$(dirname "$0")/../../..")
exec "$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated bloodmoon --visible --seconds 0 \
    --world mm7 --map bloodmoon.blv --assets "$repo/assets_dev" --extra-mount "$repo/output/bloodmoon/mount" \
    --set video.vsync=true "$@"
