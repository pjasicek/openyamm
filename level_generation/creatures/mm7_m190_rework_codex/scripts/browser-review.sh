#!/usr/bin/env bash
# Review the staged source GLBs on the local repository server.
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
python3 "$p/scripts/viewer.py"
"$p/scripts/browser.sh" "$p/../claude_shared/check_viewer.mjs" 'http://127.0.0.1:8912/level_generation/creatures/mm7_m190_rework_codex/review/viewer/?tier=0&role=attack_melee&view=three-quarter&t=0.56#mm7_m190' 120 > "$p/review/metrics/viewer-check.json"
"$p/scripts/browser.sh" "$p/scripts/shots.mjs" > "$p/work/photos.log"
