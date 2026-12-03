#!/usr/bin/env bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$project/../../.." && pwd)
cd "$project/work"
export TMPDIR="/proc/$$/cwd/tmp"
node ../scripts/captures.mjs > viewer_shots.log 2>&1
node "$repo/level_generation/creatures/claude_shared/check_viewer.mjs" http://127.0.0.1:18406/review/viewer/ > viewer_check.log 2>&1
