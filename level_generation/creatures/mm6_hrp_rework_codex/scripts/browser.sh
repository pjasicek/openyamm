#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p/work/tmp"
# Chrome's local socket address must fit Linux's 108-byte Unix socket limit.
export TMPDIR=/proc/$$/cwd
base='http://127.0.0.1:8912/level_generation/creatures/mm6_hrp_rework_codex/review/viewer/'
node "$p/../claude_shared/check_viewer.mjs" "$base#mm6_hrp" 90 > "$p/review/viewer-check.json"
node "$p/scripts/shots.mjs" > "$p/work/logs/shots.log"
node "$p/scripts/shots.mjs" --playback > "$p/work/logs/playback.log"
