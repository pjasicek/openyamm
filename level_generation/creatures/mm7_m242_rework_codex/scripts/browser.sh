#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$p/work"
export TMPDIR="/proc/$$/cwd/tmp"
url=http://127.0.0.1:8912/level_generation/creatures/mm7_m242_rework_codex/review/viewer/
if [[ ${1:-} == check ]]; then
    node "$repo/level_generation/creatures/claude_shared/check_viewer.mjs" "$url" > "$p/review/metrics/viewer-check.json" && rc=0 || rc=$?
    echo "$rc" > "$p/review/metrics/viewer-exit.txt"
    exit "$rc"
else
    levels=(0 1 2 3)
    if [[ -n ${1:-} ]]; then
        [[ $1 =~ ^[0-3]$ ]]
        levels=("$1")
    fi
    for lod in "${levels[@]}"; do node "$p/scripts/shots.mjs" "$lod"; done > "$p/review/metrics/shots.log"
fi
