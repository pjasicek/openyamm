#!/usr/bin/env bash
# Candidate viewer of a family in a scratch dir (candidate_viewer.py) and check_viewer on it.
# Usage: candidate_viewer_check.sh <family id> <glb> <scratch dir under creatures/> <json out>
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
HEAVYSLOT_PRIO=1 "$c/rise_of_baa/scripts/heavyslot.sh" 8 python3 \
  "$c/rob_fallen_angel_claude/scripts/candidate_viewer.py" "$1" "$2" "$3" || exit 1
node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/$3/review/viewer/index.html" \
  180 > "$4" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$4" | tr -d '\n ')"
