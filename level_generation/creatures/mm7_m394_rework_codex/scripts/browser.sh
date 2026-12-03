#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p/work"
mkdir -p tmp
export TMPDIR="/proc/$$/cwd/tmp"
u=http://127.0.0.1:8912/level_generation/creatures/mm7_m394_rework_codex/review/viewer/
node "$p/../claude_shared/check_viewer.mjs" "$u" > "$p/review/logs/viewer-check.json"
node "$p/scripts/shots.mjs" > "$p/review/logs/shots.txt"
node "$p/scripts/shots.mjs" --playback > "$p/review/logs/playback.txt"
