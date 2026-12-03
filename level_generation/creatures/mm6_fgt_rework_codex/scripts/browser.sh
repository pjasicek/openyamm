#!/bin/bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p/work"
export TMPDIR="/proc/$$/cwd/tmp"
node ../scripts/captures.mjs > captures.log
node "$p/../claude_shared/check_viewer.mjs" http://127.0.0.1:8912/level_generation/creatures/mm6_fgt_rework_codex/review/viewer/ > "$p/review/gates/viewer.json"
