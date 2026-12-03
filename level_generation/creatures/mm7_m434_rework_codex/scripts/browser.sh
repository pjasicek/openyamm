#!/usr/bin/env bash
set -eu
proj=$(cd "$(dirname "$0")/.." && pwd)
shared="$proj/../claude_shared"
cd "$proj/work"
export TMPDIR="/proc/$$/cwd"
if [[ "${1:-}" == "--playback" ]]; then
  exec node "$proj/scripts/shots.mjs" --playback
fi
for stem in mm7_m434 mm8_m560; do
  node "$shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/mm7_m434_rework_codex/review/viewer/#$stem" > "$proj/review/logs/viewer_$stem.json" 2>&1
done
node "$proj/scripts/shots.mjs" > "$proj/review/logs/shots.txt" 2>&1

