#!/bin/bash
set -eu
p="$PWD"
python3 scripts/pupil.py
cd work/tmp
export TMPDIR=/proc/$$/cwd
node "$p/../claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/mm6_bh_rework_codex/review/viewer/#mm6_bh" > "$p/review/logs/viewer.json.tmp"
mv "$p/review/logs/viewer.json.tmp" "$p/review/logs/viewer.json"
node "$p/scripts/shots.mjs" --underside > "$p/review/logs/underside.log"
python3 "$p/scripts/sheets.py"
