#!/bin/bash
set -eu
p="$PWD"; cd work/tmp; export TMPDIR=/proc/$$/cwd
url="http://127.0.0.1:8912/level_generation/creatures/mm6_bh_rework_codex/review/viewer/#mm6_bh"
node "$p/../claude_shared/check_viewer.mjs" "$url" > "$p/review/logs/viewer.json"
node "$p/scripts/shots.mjs" > "$p/review/logs/shots.log"
node "$p/scripts/shots.mjs" --socket > "$p/review/logs/socket_shots.log"
