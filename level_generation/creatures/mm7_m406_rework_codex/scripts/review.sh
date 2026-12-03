#!/usr/bin/env bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$project/../../.." && pwd)
cd "$project/work"
# Chromium's singleton socket needs a path shorter than sockaddr_un.sun_path.
export TMPDIR="/proc/$$/cwd/tmp"
case "$1" in
  shots) cmd=(node "$project/scripts/captures.mjs");;
  check) cmd=(node "$repo/level_generation/creatures/claude_shared/check_viewer.mjs" http://127.0.0.1:18406/review/viewer/);;
esac
"$repo/output/xeen_model_remake/heavyslot.sh" 6 "${cmd[@]}" > "$project/work/viewer_$1.log" 2>&1
rc=$?
exit "$rc"
