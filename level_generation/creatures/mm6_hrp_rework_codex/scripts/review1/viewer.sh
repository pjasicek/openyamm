#!/usr/bin/env bash
set -eu
p=$(realpath "$(dirname "$0")/../..")
cd "$p/work/tmp"
export TMPDIR=/proc/$$/cwd
base='http://127.0.0.1:8912/level_generation/creatures/mm6_hrp_rework_codex/review/viewer/'
node "$p/../claude_shared/check_viewer.mjs" "$base#mm6_hrp" 90 > "$p/review/viewer-check.json"
