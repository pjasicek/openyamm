#!/usr/bin/env bash
# Republish the Water spirit's composite row with its own viewer focuses (row "viewer_focuses": the bounding-box guess
# left the head focus empty), rebuild the review viewer from the engine copies, check_viewer and check_composite.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_water_spirit_claude
python3 "$s/publish_row.py" water_spirit
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" water_spirit 2>&1 | grep -E "VIEWER|MANIFEST"
grep -o "const focuses = {[^;]*;" "$p/review/viewer/review.js"
node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_water_spirit_claude/review/viewer/index.html" 180 \
    > "$p/work/install/check_viewer_installed.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"|consoleErrors' "$p/work/install/check_viewer_installed.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$p/review/gates/check_composite_install.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
grep -A6 '"family": "water_spirit"' "$p/review/gates/check_composite_install.json"
tail -3 "$p/review/gates/check_composite_install.json"
