#!/usr/bin/env bash
# viewer_check.sh <short temporary folder>: pictures of viewer_cand (work/tmp/vs) and the shared viewer check. Chrome's socket path must stay under 108 characters, so the project's own work/tmp is too long.
set -u; P="$(cd "$(dirname "$0")/.." && pwd)"; export TMPDIR="$1"
timeout 500 bash "$P/../opus_wave/heavy3.sh" 6 node "$P/viewer_cand/shots.mjs" "$P/work/tmp/vs" all 2>&1 | tail -4 | cut -c1-300
timeout 500 bash "$P/../opus_wave/heavy3.sh" 6 node "$P/../claude_shared/check_viewer.mjs" http://127.0.0.1:8912/level_generation/creatures/mm7_m174_opus/viewer_cand/index.html 180 2>&1 | tail -12 | cut -c1-400
