#!/bin/bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p/work/tmp"
export TMPDIR="/proc/$$/cwd"
url='http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/viewer/#mm6_bat'
node "$p/../claude_shared/check_viewer.mjs" "$url" > "$p/review/logs/viewer.json"
node "$p/scripts/shots.mjs" > "$p/review/logs/shots.log"
node "$p/scripts/shots.mjs" --playback > "$p/review/logs/playback.log"
